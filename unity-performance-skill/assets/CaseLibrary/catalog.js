const catalog = [
  {
    "id": "car",
    "title": "六轮车 · 3D 光照",
    "group": "render",
    "repo": "UnityLightingSystem",
    "revision": "e059a0dbd1cbde1c7187f5e2e9b761a9d377fbd0",
    "source": "LightingBench/Results/",
    "path": "projects/car/index.html",
    "cover": "projects/car/native.jpg",
    "mark": "46 组对照",
    "shortcuts": [
      [
        "渲染比例",
        "#case=native"
      ],
      [
        "补光",
        "#case=grade"
      ],
      [
        "反射",
        "#case=each"
      ]
    ],
    "number": "01"
  },
  {
    "id": "lighting-2d",
    "title": "茶屋 · 2D 光照",
    "group": "render",
    "repo": "Unity2DLightingLab",
    "revision": "1f2ae4ec97af38201066b1259f430bcbb19868b8",
    "source": "docs/",
    "path": "../../../unity-shader-skill/assets/LightingLab/preview/index.html",
    "cover": "../../../unity-shader-skill/assets/LightingLab/preview/all-59.webp",
    "mark": "5 种模式",
    "shortcuts": [
      [
        "Normal",
        "?case=normal"
      ],
      [
        "Mask",
        "?case=mask"
      ],
      [
        "HDR",
        "?case=hdr"
      ]
    ],
    "number": "02"
  },
  {
    "id": "texture",
    "title": "纹理尺寸",
    "group": "art",
    "repo": "UnityTextureSizeLab",
    "revision": "a6ee4ed30b58f838b5ab1623659da61ca9989e72",
    "source": "source/",
    "path": "projects/texture/index.html",
    "cover": "projects/texture/after.png",
    "mark": "纹理对象内存",
    "number": "03"
  },
  {
    "id": "slice",
    "title": "UI 九宫格",
    "group": "art",
    "repo": "UnityNineSliceLab",
    "revision": "9b693be81cb4fb41950f78aadfabf2dc3ed34fca",
    "source": "source/",
    "path": "projects/slice/index.html",
    "cover": "projects/slice/after.png",
    "mark": "纹理首层数据量",
    "number": "04"
  },
  {
    "id": "ripple",
    "title": "水波特效",
    "group": "render",
    "repo": "UnityRippleShaderLab",
    "revision": "93b9f02ba1e5a848fd2aacb326b1c65fddafa3ec",
    "source": "source/",
    "path": "projects/ripple/index.html",
    "cover": "projects/ripple/after.png",
    "mark": "LZ4 材质包大小",
    "number": "05"
  },
  {
    "id": "atlas",
    "title": "动画图集",
    "group": "art",
    "repo": "UnityAnimationAtlasLab",
    "revision": "25bc1c5f002d6a7d4c854ab929edb0cb346a5a01",
    "source": "source/",
    "path": "projects/atlas/index.html",
    "cover": "projects/atlas/after.png",
    "mark": "LZ4 材质包大小",
    "number": "06"
  },
  {
    "id": "gradient",
    "title": "单线渐变",
    "group": "art",
    "repo": "UnityGradientLab",
    "revision": "e9448dc0aaf54327c64a919a4abeabac59c0d8ea",
    "source": "source/",
    "path": "projects/gradient/index.html",
    "cover": "projects/gradient/after.png",
    "mark": "纹理首层数据量",
    "number": "07"
  },
  {
    "id": "caps",
    "title": "单轴切片",
    "group": "art",
    "repo": "UnitySingleAxisSliceLab",
    "revision": "e409987416f224289132f5e8d4cf51450e8f5e53",
    "source": "source/",
    "path": "projects/caps/index.html",
    "cover": "projects/caps/after.png",
    "mark": "纹理首层数据量",
    "number": "08"
  },
  {
    "id": "draws",
    "title": "Draw Call",
    "group": "render",
    "repo": "UnityDrawCallLab",
    "revision": "b6d237a69be58d39d93c0e77a24b144f4cd1aa87",
    "source": "source/",
    "path": "projects/draws/index.html",
    "cover": "projects/draws/after.png",
    "mark": "每帧 Draw Call",
    "number": "09"
  },
  {
    "id": "canvas",
    "title": "UI 合批",
    "group": "render",
    "repo": "UnityCanvasBatchingLab",
    "revision": "804741312a5de6e8932312cbc71872bb31dd2a18",
    "source": "source/",
    "path": "projects/canvas/index.html",
    "cover": "projects/canvas/after.png",
    "mark": "每帧 Draw Call",
    "number": "10"
  },
  {
    "id": "sprites",
    "title": "UI 图集",
    "group": "render",
    "repo": "UnitySpriteAtlasLab",
    "revision": "192e99fd4215a8841f03e8ef27961c4112bf02a1",
    "source": "source/",
    "path": "projects/sprites/index.html",
    "cover": "projects/sprites/after.png",
    "mark": "每帧 Draw Call",
    "number": "11"
  },
  {
    "id": "hud",
    "title": "血量变化才刷新 HUD",
    "group": "runtime",
    "mark": "Unity 记录 · 演算",
    "path": "rules/hud/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      60,
      2
    ],
    "unit": "次",
    "number": "12"
  },
  {
    "id": "pool",
    "title": "弹丸复用与池容量",
    "group": "runtime",
    "mark": "Unity 记录 · 演算",
    "path": "rules/pool/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      16,
      2
    ],
    "unit": "次",
    "number": "13"
  },
  {
    "id": "alloc",
    "title": "筛选结果复用缓冲区",
    "group": "runtime",
    "mark": "Unity 记录 · 实测",
    "path": "rules/alloc/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      128,
      0
    ],
    "unit": "次",
    "number": "14"
  },
  {
    "id": "active",
    "title": "只更新活跃角色",
    "group": "runtime",
    "mark": "Unity 记录 · 演算",
    "path": "rules/active/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      2048,
      45
    ],
    "unit": "个",
    "number": "15"
  },
  {
    "id": "logs",
    "title": "先判断再拼日志",
    "group": "runtime",
    "mark": "Unity 记录 · 演算",
    "path": "rules/logs/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      128,
      0
    ],
    "unit": "次",
    "number": "16"
  },
  {
    "id": "tint",
    "title": "不同颜色共用材质",
    "group": "runtime",
    "mark": "Unity 记录 · 演算",
    "path": "rules/tint/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      2,
      1
    ],
    "unit": "份",
    "number": "17"
  },
  {
    "id": "load",
    "title": "冷加载与缓存命中",
    "group": "runtime",
    "mark": "Unity 记录 · 实测",
    "path": "rules/load/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      100.958,
      0.379
    ],
    "unit": "ms",
    "number": "18"
  },
  {
    "id": "leases",
    "title": "实例独立释放",
    "group": "runtime",
    "mark": "Unity 记录 · 演算",
    "path": "rules/leases/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      2,
      2
    ],
    "unit": "个",
    "number": "19"
  },
  {
    "id": "late",
    "title": "关闭后迟到的加载结果",
    "group": "runtime",
    "mark": "Unity 记录 · 演算",
    "path": "rules/late/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      1,
      0
    ],
    "unit": "个",
    "number": "20"
  },
  {
    "id": "bundle",
    "title": "可选内容延迟加载",
    "group": "runtime",
    "mark": "Unity 记录 · 演算",
    "path": "rules/bundle/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      1,
      0
    ],
    "unit": "个",
    "number": "21"
  },
  {
    "id": "tail",
    "title": "平均值之外的慢帧",
    "group": "runtime",
    "mark": "Unity 记录 · 实测",
    "path": "rules/tail/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      3.2,
      0
    ],
    "unit": "μs",
    "number": "22"
  },
  {
    "id": "passes",
    "title": "合并重叠着色步骤",
    "group": "runtime",
    "mark": "Unity 记录 · 演算",
    "path": "rules/passes/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      16,
      8
    ],
    "unit": "次",
    "number": "23"
  },
  {
    "id": "hits",
    "title": "多个命中特效共用一个宿主",
    "group": "runtime",
    "mark": "Unity 记录 · 实测",
    "path": "rules/hits/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      160,
      160
    ],
    "unit": "px",
    "number": "24"
  },
  {
    "id": "emit",
    "title": "发射器移动后保留旧爆点",
    "group": "runtime",
    "mark": "Unity 记录 · 演算",
    "path": "rules/emit/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      2,
      2
    ],
    "unit": "个",
    "number": "25"
  },
  {
    "id": "chunk",
    "title": "同类角色按块更新",
    "group": "runtime",
    "mark": "Unity 记录 · 演算",
    "path": "rules/chunk/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      3000,
      24
    ],
    "unit": "次",
    "number": "26"
  },
  {
    "id": "world",
    "title": "碰撞查询选对物理世界",
    "group": "runtime",
    "mark": "Unity 记录 · 演算",
    "path": "rules/world/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      1,
      1
    ],
    "unit": "个",
    "number": "27"
  },
  {
    "id": "pickup",
    "title": "两个角色争抢一个掉落物",
    "group": "runtime",
    "mark": "Unity 记录 · 演算",
    "path": "rules/pickup/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      2,
      1
    ],
    "unit": "个",
    "number": "28"
  },
  {
    "id": "depth",
    "title": "平面碰撞与深度偏移",
    "group": "runtime",
    "mark": "Unity 记录 · 实测",
    "path": "rules/depth/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      1,
      1
    ],
    "unit": "次",
    "number": "29"
  },
  {
    "id": "actors",
    "title": "独立角色只更新目标对象",
    "group": "runtime",
    "mark": "Unity 记录 · 演算",
    "path": "rules/actors/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      2,
      1
    ],
    "unit": "个",
    "number": "30"
  },
  {
    "id": "grid",
    "title": "空间网格减少碰撞候选",
    "group": "runtime",
    "mark": "Unity 记录 · 实测",
    "path": "rules/grid/index.html",
    "source": "examples/performance-cases/Verification.json",
    "preview": [
      1378,
      70
    ],
    "unit": "对",
    "number": "31"
  },
  {
    "id": "water",
    "title": "连续水花复用显存资源",
    "group": "runtime",
    "mark": "Unity 记录 · 实测",
    "path": "rules/water/index.html",
    "source": "examples/performance-cases/WaterReuse.json",
    "preview": [
      4,
      1
    ],
    "unit": "份",
    "number": "32"
  },
  {
    "id": "floor",
    "title": "空包里装了什么",
    "group": "deploy",
    "mark": "WebGL 实测",
    "path": "rules/floor/index.html",
    "source": "examples/webgl-floor/README.md",
    "preview": [
      2178782,
      3270307
    ],
    "unit": "B",
    "number": "33"
  },
  {
    "id": "versions",
    "title": "升级编辑器后包体变了吗",
    "group": "deploy",
    "mark": "WebGL 实测",
    "path": "rules/versions/index.html",
    "source": "examples/webgl-floor/README.md",
    "preview": [
      2079030,
      2179850
    ],
    "unit": "B",
    "number": "34"
  },
  {
    "id": "strip",
    "title": "裁剪真的变小了吗",
    "group": "deploy",
    "mark": "WebGL 实测",
    "path": "rules/strip/index.html",
    "source": "examples/webgl-floor/README.md",
    "preview": [
      4655859,
      3289108
    ],
    "unit": "B",
    "number": "35"
  },
  {
    "id": "network",
    "title": "只换网络看首屏",
    "group": "deploy",
    "mark": "WebGL 实测",
    "path": "rules/network/index.html",
    "source": "examples/webgl-delivery/README.md",
    "preview": [
      2522.0,
      32327.0
    ],
    "unit": "ms",
    "number": "36"
  },
  {
    "id": "cpu",
    "title": "只降 CPU 看交互",
    "group": "deploy",
    "mark": "WebGL 实测",
    "path": "rules/cpu/index.html",
    "source": "examples/webgl-delivery/README.md",
    "preview": [
      222.0,
      362.0
    ],
    "unit": "ms",
    "number": "37"
  },
  {
    "id": "cache",
    "title": "缓存回访省了多少时间",
    "group": "deploy",
    "mark": "WebGL 实测",
    "path": "rules/webgl-cache/index.html",
    "source": "examples/webgl-delivery/README.md",
    "preview": [
      2522.0,
      460.0
    ],
    "unit": "ms",
    "number": "38"
  },
  {
    "id": "first-use",
    "title": "首包与第一次使用",
    "group": "deploy",
    "mark": "WebGL 实测",
    "path": "rules/first-use/index.html",
    "source": "examples/webgl-delivery/README.md",
    "preview": [
      4562131,
      4543714
    ],
    "unit": "B",
    "number": "39"
  },
  {
    "id": "saver",
    "title": "低流量档只下载一次",
    "group": "deploy",
    "mark": "合成用例",
    "path": "rules/saver/index.html",
    "source": "unity-performance-skill/references/webgl-tiers.md",
    "preview": [
      1200,
      900
    ],
    "unit": "B",
    "number": "40"
  },
  {
    "id": "parity",
    "title": "内容变少也算优化吗",
    "group": "deploy",
    "mark": "合成用例",
    "path": "rules/parity/index.html",
    "source": "unity-performance-skill/references/webgl-size.md",
    "preview": [
      900,
      800
    ],
    "unit": "B",
    "number": "41"
  },
  {
    "id": "budget",
    "title": "总量下降，单文件却变大",
    "group": "deploy",
    "mark": "合成用例",
    "path": "rules/budget/index.html",
    "source": "unity-performance-skill/references/webgl-size.md",
    "preview": [
      1500,
      1440
    ],
    "unit": "B",
    "number": "42"
  },
  {
    "id": "retry",
    "title": "下载中断后能否启动",
    "group": "deploy",
    "mark": "规则演算",
    "path": "rules/retry/index.html",
    "source": "unity-performance-skill/references/webgl-validation.md",
    "preview": [
      1000,
      600
    ],
    "unit": "B",
    "number": "43"
  },
  {
    "id": "blocks",
    "title": "纹理压缩按块计费",
    "group": "deploy",
    "mark": "规则演算",
    "path": "rules/blocks/index.html",
    "source": "unity-performance-skill/references/game-saver.md",
    "preview": [
      4194304,
      1048576
    ],
    "unit": "B",
    "number": "44"
  },
  {
    "id": "pacing",
    "title": "连续慢帧何时触发降档",
    "group": "deploy",
    "mark": "规则演算",
    "path": "rules/pacing/index.html",
    "source": "unity-performance-skill/references/mobile-frame-pacing.md",
    "preview": [
      40,
      25
    ],
    "unit": "ms",
    "number": "45"
  }
];
