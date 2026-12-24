"""Build portable, self-contained lessons from the measured Qin Optimization fixtures."""
import argparse
import html
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / "unity-performance-skill/assets/CaseLibrary"


def read_modules():
    modules = json.loads((HERE / "modules.json").read_text(encoding="utf-8"))
    items = {}
    seen = set()
    for module in modules:
        if module["id"] in seen or not module["items"]:
            raise ValueError(f"Empty or duplicate module: {module['id']}")
        seen.add(module["id"])
        for key, label, *guide in module["items"]:
            if key in items or not label or len(guide) != (0 if key in {"car", "lighting-2d"} else 1):
                raise ValueError(f"Check the module and instructions for {key}")
            items[key] = guide[0] if guide else ""
    return modules, items


def write_navigation(modules, guides, manifest):
    missing = set(guides).symmetric_difference(item["id"] for item in manifest)
    if missing:
        raise ValueError(f"Unmatched case IDs: {sorted(missing)}")
    navigation = []
    for module in modules:
        navigation.append({**module, "items": [item[:2] for item in module["items"]]})
    data = json.dumps(navigation, ensure_ascii=False, indent=2)
    (BASE / "modules.js").write_text("const topics = " + data + ";\n", encoding="utf-8")
    for card in manifest:
        if not card.get("repo") or not guides[card["id"]]:
            continue
        page = BASE / card["path"]
        content, count = re.subn(r"(<article><h1>[^<]+</h1><p>)[^<]*(</p>)",
                                 lambda m: m[1] + html.escape(guides[card["id"]]) + m[2],
                                 page.read_text(encoding="utf-8"))
        if count != 1:
            raise ValueError(f"Missing instruction area: {page}")
        # The parent handles navigation when a comparison is embedded.
        marker = '<script>if(window!==window.top)document.getElementById("home").style.visibility="hidden";</script>'
        if marker not in content:
            content = content.replace("</header>", "</header>" + marker, 1)
        page.write_text(content, encoding="utf-8")


def build(owner):
    modules, guides = read_modules()
    template = (HERE / "lab.html").read_text(encoding="utf-8")
    theme = (BASE / "theme.css").read_text(encoding="utf-8").split("#qin {")[0]
    results = json.loads((owner / "examples/performance-cases/Verification.json").read_text())["cases"]
    recorded = {}
    cards = []
    group = "runtime"

    def page(slug, title, mark, source, pick, items, measure, labels, unit, formula, limit,
             calculation="", slider=None, kind="bars", math=True):
        assert all(slug != card["id"] for card in cards)
        model = dict(source=source, pick=pick, items=items, measure=measure, labels=labels.split("|"),
                     unit=unit, formula=formula, limit=limit, range=slider, kind=kind, math=math)
        assert len(model["labels"]) == 2 and items
        # The grouped installer excludes Cache directories on every platform.
        folder = BASE / "rules" / ("webgl-cache" if slug == "cache" else slug)
        folder.mkdir(parents=True, exist_ok=True)
        values = dict(TITLE=html.escape(title), METHOD=html.escape(guides[slug]), GROUP=group, MARK=html.escape(mark), THEME=theme,
                      MODEL=json.dumps(model, ensure_ascii=False, indent=1).replace("</", "<\\/"),
                      CALCULATE=calculation)
        text = re.sub(r"__([A-Z]+)__", lambda m: values[m[1]], template)
        (folder / "index.html").write_text(text, encoding="utf-8")
        cards.append(dict(id=slug, title=title, group=group, mark=mark, path=(folder / "index.html").relative_to(BASE).as_posix(),
                          source=source.splitlines()[0]))

    def runtime(slug, method, title, pick, items, measure, labels, unit, formula, limit,
                calc="", slider=None, kind="events", mode="演算"):
        name, = (k for k in results if k.split(".")[1].startswith(method))
        case = results[name]
        assert case["result"] == "Passed" and name not in recorded
        recorded[name] = slug
        source = "examples/performance-cases/Verification.json\n" + name + "\n" + "\n".join(case["observations"])
        page(slug, title, "Unity 记录 · " + mode, source, pick, items, measure, labels, unit, formula, limit, calc, slider, kind)

    runtime("hud","HudRefreshes","血量变化才刷新 HUD","更新方式",
            [["检查每帧",60,2,"60 帧里血量只变了两次。"],["重新挂载",60,4,"重新挂载时还要同步当前值。"]],
            "写入次数变化","每帧刷新|按需刷新","次","按需写入 = 变化次数 + 挂载同步次数。",
            "Unity 回放的可见区间是 60 帧，包含挂载检查时总写入为 4 次。其余频率由滑杆演算。",
            "b=x+(i?2:0); note=i?'两次挂载也需要写入。':'每次变化写入一次。';",["60 帧内数值变化",0,60,1,2," 次"])
    runtime("pool","PrewarmedProjectiles","弹丸复用与池容量","每波发射",
            [["2 发",16,2,""],["4 发",32,4,""],["8 发",64,8,""]],"创建次数变化","逐发创建|预热复用","次",
            "逐发创建 = 波数 × 每波弹数。波间全部归还，池只需容纳一波。",
            "实测 8 波共命中 16 次，创建从 16 次变为 2 次。池满和旧回调另有校验。",
            "b=[2,4,8][i];a=b*x;note='每波结束后归还 '+b+' 个对象。';",["发射波数",1,20,1,8," 波"])
    runtime("alloc","ColdGrowth","筛选结果复用缓冲区","缓冲策略",
            [["复用已预热",128,0,"结果校验和仍为 1658。"],["首次扩容",128,1,"冷启动扩容仍然分配了一次。"]],
            "主线程 GC.Alloc 事件差","临时结果|当前策略","次","同样的 64 次筛选，统计 GC.Alloc 事件。","事件次数不等于分配字节数。",mode="实测")
    runtime("active","ActiveSetMatches","只更新活跃角色","每帧访问",
            [["回放",2048,45,"16 次更新后位置和顺序一致。"],["全部激活",2048,2048,"全部活跃时跳过空槽没有收益。"]],
            "访问槽位变化","遍历全部|活跃列表","个","总槽位 = 128 × 16。活跃列表只访问实际参与者。","回放共访问 45 个活跃槽位。全部激活是边界演算。")
    runtime("logs","DisabledDiagnostics","先判断再拼日志","日志开关",
            [["关闭",128,0,"关闭日志时，不再为每个角色拼字符串。"],["开启",128,128,"开启后仍然构造消息。"]],
            "格式化调用变化","提前拼接|按开关拼接","次","调用数 = 角色数 × 每个角色的日志次数。","实测禁用时 128 次变为 0，启用时验证了一条消息能到达。",
            "a=x;b=i?x:0;",["角色数量",1,512,1,128," 个"])
    runtime("tint","SharedSpriteMaterial","不同颜色共用材质","角色状态",
            [["同时显示",2,1,"两种颜色可以共享同一份材质。"],["移除一个",1,1,"剩余角色仍保留材质绑定。"]],
            "材质份数变化","逐个克隆|共享材质","份","一个克隆对应一个可见角色。共享材质只保留一份。","实测验证了独立染色和移除。逐个克隆为参照模型。")
    runtime("load","ColdLoadAndWarm","冷加载与缓存命中","比较阶段",
            [["再次读取",100.958,0.379,"两次读取拿到同一个资源。"],["克隆第二个",100.958,0.468,"克隆依赖原始资源仍被持有。"],["激活对象",100.958,0.062,"激活与加载是两个不同阶段。"]],
            "相对首次读取的时长差","首次读取|选中阶段","ms","同一段 Editor Play Mode 回放，按阶段读数。","各阶段任务不同，不能把时长差当成真机提速。",kind="bars",mode="实测")
    runtime("leases","InstantiatedPeers","实例独立释放","操作",
            [["加载两个",2,2,"两个实例分别持有自己的句柄。"],["释放 A",2,1,"B 仍可独立复用。"],["释放 B",2,0,"两个句柄均已归还。"]],
            "存活句柄变化","初始持有|当前持有","个","剩余句柄 = 原始持有 − 已释放。","记录来自 Editor 的 AssetDatabaseProvider。")
    runtime("late","ClosedRequest","关闭后迟到的加载结果","完成顺序",
            [["旧请求返回",1,0,"已关闭的请求要立即释放迟到实例。"],["新请求成功",1,1,"新实例保留，旧回调无权关闭它。"]],
            "当前请求保留量","返回实例|继续持有","个","请求代号匹配且页面仍在时才接收。","在资源目录更新后，同一个缺失键允许重试。")
    runtime("bundle","LightweightCatalog","可选内容延迟加载","访问时机",
            [["首次进入",1,0,"基础入口不依赖可选包。"],["再次进入",1,0,"回访时可选包依然没有加载。"],["主动请求",1,1,"主动请求时才加载，属于演算。"]],
            "可选依赖差","直接引用|轻量目录","个","访问两次，检查可选依赖和已经加载的包。","前两次访问来自本地原生包回放。")
    runtime("tail","MatchedTicks","平均值之外的慢帧","选择统计量",
            [["中位数",3.2,0,"0 表示低于计时分辨率。"],["P95",4,2.8,"128 次采样的尾部耗时。"],["最慢",8.1,3.6,"最慢样本出现在不同更新轮次。"]],
            "单次操作耗时差","全量扫描|活跃区间","μs","排序后选同一统计量，128 次输出逐次对照。","只计目标操作。总访问量 524288 → 65984。",kind="bars",mode="实测")
    runtime("passes","CombinedShader","合并重叠着色步骤","目标数量",
            [["原始 8 个",16,8,"836 个重叠像素已对照。"],["翻倍演算",32,16,"按相同提交结构推算。"]],
            "提交次数变化","分开绘制|合并着色","次","每个对象的两次提交合为一次。","最大 RGB 差约 0.00000018。没有测量 GPU 耗时。")
    runtime("hits","SharedImpact","多个命中特效共用一个宿主","相机状态",
            [["命中时",160,160,"红、绿、蓝命中同时可见。"],["镜头移动",160,240,"蓝色命中仍在世界坐标原位。"],["生命周期结束",160,0,"粒子全部回收。"]],
            "可见蓝色像素差","初始画面|当前画面","px","按颜色统计命中特效覆盖的像素。","镜头移动改变可见面积，像素数变化不代表性能收益。",mode="实测")
    runtime("emit","WorldSpaceEmitter","发射器移动后保留旧爆点","回放进度",
            [["第二次爆发",2,2,"两处爆点使用同一个世界空间发射器。"],["全部过期",2,0,"粒子到期后全部消失。"],["再次爆发",2,1,"同一宿主可再次使用。"]],
            "粒子数量变化","最初两次|当前存活","个","存活量 = 累计发射 − 到期数量。","记录验证位置与回收，不表示耗时节省。")
    runtime("chunk","ChunkJob","同类角色按块更新","对照项",
            [["批次",3000,24,"3000 个角色分成 24 块处理。"],["共享目标",6000,2,"两个跟随周期各读取一次目标快照。"]],
            "处理单元变化","逐个处理|分块或共享","次","逐个读取 = 角色数 × 周期数。每个跟随周期只取一份共享目标。","3000 个角色、24 块为记录值，逐个读取为演算。不能换算成提速倍数。")
    runtime("world","ComponentAndLow","碰撞查询选对物理世界","查询目标",
            [["相同世界",1,1,"碰撞对象在当前物理世界中。"],["不同世界",1,0,"另一个物理世界的对象不会被当前查询找到。"]],
            "示意命中变化","目标数量|查询命中","个","目标必须属于查询使用的物理世界。","用单个目标说明回放验证的隔离规则。")
    runtime("pickup","PickupReservation","两个角色争抢一个掉落物","状态",
            [["同时拾取",2,1,"只有一个有效认领者。"],["目标消失",2,0,"失效认领先撤销。"],["重新认领",2,1,"旧代号不能再结算本次拾取。"]],
            "认领状态","竞争者|有效认领","个","掉落物同时只允许一个有效认领。","校验失去目标和回收复用时的归属。")
    runtime("depth","PlanarDots","平面碰撞与深度偏移","射线深度",
            [["Z = 0",1,1,"射线在路径的 25% 处命中。"],["Z = 0.5",1,0,"XY 路径相同，深度不同就错过碰撞体。"]],
            "射线结果","发射射线|命中次数","次","对照从 X = −2 到 2 的同一条射线。","此处边界只适用于用例中的碰撞体。",mode="实测")
    runtime("actors","SmallAuthored","独立角色只更新目标对象","选择动作",
            [["角色单独移动",2,1,"同组角色保留自己的位置与表现。"],["整组移动",2,2,"组变换会作用于两个子对象。"]],
            "影响对象变化","组内角色|受影响角色","个","按动作选择独立对象或共同父节点。","用两个对象示意，保留各自的表现状态。")
    runtime("grid","SweptGrid","空间网格减少碰撞候选","筛选阶段",
            [["网格候选",1378,70,"只把相邻区域的运动对象交给精查。"],["实际命中",1378,68,"精查后 68 对命中，和全量检查一致。"]],
            "配对数量变化","全量检查|选中阶段","对","53 个对象的全量配对 = 53 × 52 ÷ 2。","70 对候选与 68 对确认命中来自同一条轨迹。",mode="实测")
    assert set(recorded) == set(results)
    water = json.loads((owner / "examples/performance-cases/WaterReuse.json").read_text())["costs"]
    assert water["cold"]["casts"] == water["warm"]["casts"] == 4
    page("water","连续水花复用显存资源","Unity 记录 · 实测","examples/performance-cases/WaterReuse.json",
         "资源类型",[[label,water["cold"][key],water["warm"][key],"4 次施放之间，空闲求解步数均为 0。"] for label,key in
                      [("求解器","solverOwners"),("纹理","filmTextures"),("粒子缓冲","particleBuffers")]],
         "资源创建变化","每次重建|保持激活","份","按资源身份去重，比较四次施放。","复用后仍须在最后一次使用结束时释放。",kind="events")

    group = "deploy"
    floor = "examples/webgl-floor/README.md"
    delivery = "examples/webgl-delivery/README.md"
    base = "unity-performance-skill/references/"
    def table(doc, prefix):
        line, = (s for s in (owner / doc).read_text().splitlines() if s.startswith("| " + prefix + " |"))
        return [v.strip() for v in line.strip("|").split("|")[1:]]
    def sizes(label):
        return [int(x.replace(",","")) for x in table(floor,label)]
    def lesson(key, title, source, pick, rows, measure, labels, unit, formula, limit,
               calc="", slider=None, mark="WebGL 实测", math=True):
        page(key,title,mark,source,pick,rows,measure,labels,unit,formula,limit,calc,slider,math=math)

    sizesets=[("空场景","Lowest observed clear"),("单网格","Lowest observed single pass"),
              ("Canvas","Canvas, UI/Default, explicit exceptions")]
    lesson("floor","空包里装了什么",floor,"绘制内容",
           [[name,*sizes(key)[2:],"同为 Unity 6.7，切换内容再看管线差异。"] for name,key in sizesets],
           "首载响应体差值","Built-in|URP","B","同一编辑器、同一画面目标，对比浏览器实际收到的响应体。","空场景只清屏。单网格与 Canvas 的工作量不同。")
    lesson("versions","升级编辑器后包体变了吗",floor,"渲染管线",
           [[label,sizes("Lowest observed single pass")[i],sizes("Lowest observed single pass")[i+2],
             "两个版本都使用单网格、单通道场景。"] for i,label in enumerate(["Built-in","URP"])],
           "首载响应体差值","Unity 6.3|Unity 6.7","B","按管线对齐相同探针，比较最低观测值。","版本与可用设置同时变化，不能把差额全归功于某一开关。")
    diffs=re.findall(r"^\| "+chr(96)+r"(\w+)"+chr(96)+r" \| ([\d,]+) \| "+chr(96)+r"(\w+)"+chr(96)+r" \| ([\d,]+) \|", (owner/floor).read_text(), re.M)
    assert len(diffs)==5
    lesson("strip","裁剪真的变小了吗",floor,"单项实验",
           [[title,int(a.replace(",","")),int(b.replace(",","")),start+" → "+end] for title,(start,a,end,b) in
            zip(["后处理","LTO","换材质","变体","安全设置"],diffs)],
           "下载字节变化","原方案|候选方案","B","每次只对比一对已记录的输出。","URP 6.7 单通道探针。安全设置在此样例上会增加体积。")
    labels=["Wi-Fi","Wi-Fi · 4×","3G","3G · 4×"]
    runs=[table(delivery,k) for k in ["wifi","wifiSlowCpu","threeGNative","threeG"]]
    def measured(i,col):
        return float(runs[i][col])
    lesson("network","只换网络看首屏",delivery,"CPU 降速",
           [[label,measured(i,3),measured(i+2,3),"20 Mbps · 40 ms → 1.2 Mbps · 400 ms"] for i,label in enumerate(["原速","4×"])],
           "首屏可见时间差","Wi-Fi|3G","ms","固定 CPU 和同一发布包，改变带宽与时延。","来自单轮 1280×720 浏览器回放，不能视为真机保证。")
    lesson("cpu","只降 CPU 看交互",delivery,"固定网络",
           [[label,measured(i,5),measured(i+1,5),"操作帧率 "+runs[i][6]+" → "+runs[i+1][6]+" FPS"] for label,i in [("Wi-Fi",0),("3G",2)]],
           "操作被接受的时差","原速|CPU 降速 4×","ms","固定网络，从点击到交互被接受。","每个环境各一次，数值不能作为稳定提速结论。")
    lesson("cache","缓存回访省了多少时间",delivery,"网络与 CPU",
           [[s,measured(i,3),measured(i,4),"回访时 3 个压缩运行文件的传输均为 0 B。"] for i,s in enumerate(labels)],
           "可见时间变化","首次访问|缓存回访","ms","同一浏览器上下文返回页面。","时间包含加载与初始化。0 B 只指三个压缩文件。")
    lesson("first-use","首包与第一次使用",delivery,"统计范围",
           [["运行文件",4562131,4543714,"三份 Brotli 资源体。"],["首屏",4562131,4601287,"加上 HTML 和加载器。"],
            ["强化效果",4562131,4605889,"再取配置 269 B 与事件包 4333 B。"]],
           "与 ZIP 文件的差值","磁盘 ZIP|实际请求体","B","4,601,287 + 269 + 4,333 = 4,605,889 B。","磁盘大小和网络请求范围不同。差值不是压缩收益。")
    lesson("saver","低流量档只下载一次",base+"webgl-tiers.md","下载策略",
           [["只取精简档",1200,900,"一次只取一个兼容档。"],["重复取两档",1200,1950,"重复请求两套数据，应拦截。"],["只取原档",1200,1200,"原档保留为对照。"]],
           "首载变化","原档|当前策略","B","精简档为 50 + 750 + 100 B。双档假设共用 150 B 外壳，额外下载 1050 B 数据。",
           "合成样例。只有内容和设备兼容性都通过时才能默认选择精简档。",
           "verdict=['通过 · −25%','拦截 · 重复下载','对照组'][i];",mark="合成用例")
    lesson("parity","内容变少也算优化吗",base+"webgl-size.md","候选包",
           [["保留内容",900,800,"内容签名一致，可以继续检查运行表现。"],["缩图删帧",900,700,"贴图或动画关键帧已经变化。"]],
           "内容一致性","原包|候选包","B","先检查贴图尺寸和动画曲线，再看下载差额。","此处重放合成样例的判断，不解析用户的安装包。",
           "verdict=i?'拦截 · 内容有变':'通过 · 内容保留';",mark="合成用例")
    lesson("budget","总量下降，单文件却变大",base+"webgl-size.md","验收方式",
           [["总量预算",1500,1440,""],["严格验收",1500,1440,""]],
           "下载预算","原包|候选包","B","预算余量 = 限额 − 1440 B。严格验收还要单独检查 Wasm 增长 10 B。",
           "合成案例中的其他文件抵消了 Wasm 增量。",
           """const left=x-b;
verdict=i?'拦截 · Wasm +10 B':left<0?'超出 '+(-left)+' B':'剩余 '+left+' B';
note='总量减少 4%。预算'+(left<0?'仍缺 '+(-left):'还剩 '+left)+' B。';""",
           ["体积上限",1000,1800,10,1200," B"],"合成用例")
    lesson("retry","下载中断后能否启动",base+"webgl-validation.md","收到的响应",
           [["短响应",1000,600,"拒绝残缺响应，清理后再试。"],["重试成功",1000,1000,"重试返回完整且匹配的资源。"],["内容损坏",1000,1000,"长度相同，内容校验仍然失败。"]],
           "启动校验","期望长度|实际收到","B","先检查长度，再核对完整性。失败时不启动播放器。","用 1000 B 模拟响应。实际发布需要验证服务端和浏览器。",
           "verdict=['拦截 · 不完整','通过 · 可启动','拦截 · 内容不符'][i];",mark="规则演算")
    lesson("blocks","纹理压缩按块计费",base+"game-saver.md","ASTC 块尺寸",
           [["4 × 4",4194304,1048576,""],["6 × 6",4194304,467856,""],["12 × 12",4194304,118336,""]],
           "纹理首层变化","RGBA32|ASTC","B","每边块数 = 向上取整（边长 ÷ 块宽）。每个 ASTC 块占 16 B。",
           "方形纹理首层估算。需确认目标平台支持和实际画质，不含 Mip 与对齐开销。",
           "const side=Math.ceil(x/[4,6,12][i]);a=x*x*4;b=side*side*16;note=side+' × '+side+' 个压缩块。';",
           ["纹理边长",128,4096,128,1024," px"],"规则演算")
    lesson("pacing","连续慢帧何时触发降档",base+"mobile-frame-pacing.md","目标帧率",
           [["30 FPS",40,25,""],["60 FPS",20,25,""],["120 FPS",10,25,""]],
           "连续三秒 · 每秒过半帧使用所选耗时","预算的 120%|帧耗时","ms",
           "阈值 = 1000 ÷ 目标帧率 × 1.2。慢帧耗时须严格大于阈值。",
           "假定每个一秒窗口至少一半帧耗时相同。仅模拟过载信号，不包含设备温度和内存告警。",
           "b=x;verdict=x>a?'触发过载':'未触发';note='连续三个窗口，阈值 '+a+' ms。';",
           ["慢帧耗时",5,65,1,25," ms"],"规则演算")
    return cards, modules, guides


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("optimization",type=Path)
    args=parser.parse_args()
    cards, modules, guides = build(args.optimization.resolve(strict=True))
    projects = json.loads((HERE / "projects.json").read_text(encoding="utf-8"))
    for row in projects:
        for prop in ("cover", "path"):
            if not (BASE / row[prop]).is_file():
                raise FileNotFoundError(row[prop])
    manifest = projects + cards
    assert len(set(x["id"] for x in manifest)) == len(manifest)
    for index, row in enumerate(manifest, 1):
        row["number"] = f"{index:02d}"
    write_navigation(modules, guides, manifest)
    (BASE / "catalog.js").write_text("const catalog = " + json.dumps(manifest, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")
    raw = (args.optimization / "site/catalog/data.js").read_text(encoding="utf-8")
    registry = json.loads(raw.removeprefix("const library = ").strip().removesuffix(";"))
    references = {key: registry[key] for key in ("owners", "references", "paths")}
    assert all(r["url"].startswith("https://") for r in references["references"])
    pins = {(owner["repo"], owner["ref"]) for owner in registry["owners"].values()}
    for row in projects:
        if ("qinbatista/" + row["repo"], row["revision"]) not in pins:
            raise ValueError(f"Check the source revision for {row['repo']}")
    (BASE / "references.js").write_text(
        "const directory = " + json.dumps(references, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")
    print(len(projects), "projects and", len(cards), "rule pages")
