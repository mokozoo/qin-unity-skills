/* The standalone toolbar follows the YoFaAssets host. Cards, sections and dialogs use the shared viewer. */
function folderType(path, mime = "") {
  const ext = path.split(".").pop().toLowerCase();
  if (mime.startsWith("audio/") || /^(mp3|wav|ogg|aiff?|flac|m4a)$/.test(ext)) return "AudioClip";
  if (/^(bmp|gif|jpe?g|png|webp|psd|tga|tiff?|exr|dds)$/.test(ext)) return "Texture2D";
  return {__proto__:null, unity:"SceneAsset", prefab:"GameObject", fbx:"Mesh", obj:"Mesh", mat:"Material",
    anim:"AnimationClip", controller:"AnimatorController", vfx:"VisualEffectAsset", shader:"Shader", shadergraph:"Shader",
    ttf:"Font", otf:"Font"}[ext] || ext.toUpperCase();
}

function createProjectBrowser() {
  const total = el("package-info");
  const actions = document.querySelector(".summary-actions");
  const picker = category.parentElement;
  const scenes = node("select");
  const copy = node("button");
  const status = el("coverage");
  let local, term = "", feedback;
  const review = data.audit;
  const native = Boolean(review?.extraSources);
  const sources = native ? assets.filter(a => a.flags).concat(review.extraSources) : assets;
  const playerTotal = total.onclick;
  const playerTitle = total.title;
  const playerHeading = el("package-heading").textContent;
  const reviewTools = node("section", "review-tools");
  let allSources, lastScene;
  const reviewLabel = tr("Review", "审查");
  const flags = new Map();
  document.documentElement.dataset.workspaceAppearance = "dark";
  document.title = data.title + tr(" · Unity assets", " · Unity 素材");
  el("title").title = data.title;
  const sky = node("div", "aurora");
  sky.setAttribute("aria-hidden", "true");
  for (const tone of ["blue", "rose", "mint"]) sky.append(node("div", tone));
  document.body.prepend(sky);
  scenes.id = "asset-categories";
  scenes.setAttribute("aria-label", tr("Filter by scene", "按场景查看素材"));
  if (review) {
    document.body.classList.add("source-review");
    // Only native rows contribute to the Player total. A changed source at the
    // same path keeps its own byte count and receives no scene attribution.
    for (const asset of review.extraSources ?? assets) {
      asset.folder = true;
      asset.type = folderType(asset.path);
      asset.sceneIndices = [];
      asset.includedBy = [];
    }
    sources.sort((a, b) => b.bytes - a.bytes || a.path.localeCompare(b.path));
    const addScope = (name, items, shortcut = false) => {
      if (!items.length) return;
      const index = choices.length;
      const scope = {name, items, source:true, bytes:items.reduce((sum, row) => sum + row.bytes, 0)};
      choices.push(scope);
      if (shortcut) {
        const control = button(name + " · " + number.format(items.length), () => {
          details.close();
          showScene(index);
        });
        control.dataset.scope = index;
        reviewTools.append(control);
      }
      return scope;
    };
    const grouped = sources.filter(a => a.review?.group).sort((a,b) => a.review.group - b.review.group);
    const changes = sources.filter(a => ["resized", "shared"].includes(a.review?.action));
    const delta = changes.reduce((sum, a) => sum + (a.review.before ? a.review.before[2] - a.bytes : 0), 0);
    allSources = addScope(tr("Project sources", "全部工程源文件"), sources, true);
    addScope(tr("Updated", "已优化"), changes, true);
    addScope(tr("Duplicates", "重复图片"), grouped, true);
    addScope(tr("Near 4K · ≥3584 px", "近 4K · ≥3584 px"), sources.filter(a => a.review?.near4k), true);
    addScope(tr("Editor images", "编辑器原图"), sources.filter(a => a.review?.editor), true);
    addScope(tr("Development", "开发诊断"), sources.filter(a => a.review?.action === "development"), true);
    addScope(tr("Reviewed", "已核实用途"), sources.filter(a => a.review?.action && a.review.action !== "inspect"), true);
    addScope(tr("Check usage", "待核实用途"), sources.filter(a => a.review && !a.review.editor &&
      (a.review.near4k || a.review.group || a.flags.length || a.review.action === "inspect") &&
      (!a.review.action || a.review.action === "inspect")), true);
    flags.set("large-file", tr("File ≥ ", "文件 ≥ ") + number.format(review.maxBytes / 1e6) + " MB");
    flags.set("long-edge", tr("Edge ≥ ", "长边 ≥ ") + number.format(review.edge) + " px");
    flags.set("decode-error", tr("Unreadable image", "图片读取异常"));
    addScope(tr("Flagged", "需检查"), sources.filter(asset => asset.flags.length));
    for (const [flag, label] of flags) addScope(label, sources.filter(asset => asset.flags.includes(flag)));
    for (const [kind, label] of kindRules) addScope(label, sources.filter(asset => kindOf(asset) === kind));
    if (!native) scenes.setAttribute("aria-label", tr("Filter assets", "筛选资源"));
    const note = node("p", "hint", number.format(review.groups ?? 0) + tr(" duplicate groups · ", " 个重复组 · ") +
      size(review.repeatedBytes ?? 0) + tr(" in repeated source bytes. Package and memory savings require separate checks.",
        " 源文件重复占用。包体和内存收益需单独验证。"));
    if (delta) note.append(node("span", "reduction", tr(" Source savings ", " 源文件减少 ") + size(delta)));
    reviewTools.append(note);
    if (!native) reviewTools.append(node("p", "hint", tr(
      "No matching Unity inventory. Only project source files are shown.",
      "没有匹配的 Unity 构建清单，当前仅展示工程源文件。")));
  }
  const sourceMenu = node("optgroup");
  sourceMenu.label = tr("Project review", "工程审查");
  for (const [index, scene] of choices.entries()) {
    const count = scene.source ? " (" + number.format(scene.items.length) + ")" : "";
    const label = scene.name + count + (scene === allSources ? "" : " · " + size(scene.bytes));
    const option = new Option(label, index);
    if (scene.guid) option.dataset.sceneGuid = scene.guid;
    if (scene.source && native) sourceMenu.append(option);
    else scenes.add(option);
  }
  if (sourceMenu.children.length) scenes.append(sourceMenu);
  scenes.onchange = () => showScene(scenes.selectedIndex);
  picker.replaceChildren(node("span", "scene-caption", review && !native ? tr("Filter", "筛选") : tr("Scene", "场景")), scenes);
  copy.id = "scene-id";
  actions.append(copy);

  function sourceSummary() {
    el("package-heading").textContent = data.title + " · " + allSources.name;
    const fields = node("dl");
    addField(fields, el("package-label").textContent, exactSize(allSources));
    addField(fields, tr("Scope", "统计范围"), tr(
      "All Assets files except .meta, including Editor references and unused files.",
      "统计 Assets 下除 .meta 以外的文件，包含编辑器参考图和未使用的素材。"));
    summary(fields, sources, allSources.bytes, review.capturedAt);
    el("package-body").replaceChildren(fields);
    el("package-dialog").showModal();
  }

  function select(index) {
    clearTimeout(feedback);
    scenes.selectedIndex = index;
    const {guid, source} = choices[index];
    if (review) {
      if (!source) lastScene = index;
      el("build").textContent = source ? tr("Asset review", "资源审查") : [data.target, data.profile].filter(Boolean).join(" · ");
      el("package-label").textContent = source ? number.format(sources.length) + tr(" source files", " 个源文件")
        : tr("Build input files", "构建素材源文件");
      el("package-size").textContent = size(source ? allSources.bytes : projectBytes);
      total.title = source ? tr("Source size by type", "按类型查看源文件大小") : playerTitle;
      total.onclick = source ? sourceSummary : playerTotal;
      if (!source) el("package-heading").textContent = playerHeading;
      for (const item of reviewTools.querySelectorAll("button")) item.setAttribute("aria-pressed", String(Number(item.dataset.scope) === index));
    }
    copy.hidden = !guid;
    if (!guid) return;
    const identity = data.projectId ? data.projectId + ":" + guid : guid;
    copy.title = identity;
    copy.dataset.sceneId = identity;
    copy.setAttribute("aria-label", tr("Copy scene ID ", "复制场景 ID ") + identity);
    const label = node("span", "", "ID");
    copy.replaceChildren(label, node("span", "guid", guid.slice(0, 8)));
    copy.onclick = async () => {
      try {
        await navigator.clipboard.writeText(identity);
        label.textContent = "✓";
        clearTimeout(feedback);
        feedback = setTimeout(() => { label.textContent = "ID"; }, 1400);
      } catch {
        el("detail-name").textContent = tr("Scene ID", "场景 ID");
        el("detail-body").textContent = identity;
        details.showModal();
      }
    };
  }

  function button(label, handler) {
    const control = node("button", "", label);
    control.type = "button";
    control.onclick = handler;
    return control;
  }
  const folder = node("input");
  folder.type = "file";
  folder.setAttribute("webkitdirectory", "");
  folder.multiple = true;
  folder.hidden = true;
  const archive = node("input");
  archive.type = "file";
  archive.accept = ".apk,.aab,.ipa";
  archive.hidden = true;
  function localOptions(message) {
    el("detail-name").textContent = review && !local ? tr("Asset review", "资源审查") : tr("Open a project or package", "打开工程或安装包");
    const body = el("detail-body");
    body.replaceChildren(node("p", "hint", tr(
      "Select a Unity project or its Assets folder. Files stay in this browser. Folder view includes unused files and excludes metadata and hidden files. Use a Unity scan to see build inputs and scenes.",
      "选择 Unity 工程或 Assets 文件夹。文件仅在本机浏览。目录视图包含未使用的文件，忽略元数据和隐藏文件。构建收录和场景引用需通过 Unity 扫描确认。")),
      button(tr("Choose folder", "选择文件夹"), () => folder.click()),
      node("p", "hint", tr("Open an APK, AAB or IPA to measure the archive and inspect compressed files. Unity bundles may contain many assets.",
        "选择 APK、AAB 或 IPA，查看包体大小和每个压缩文件。一个 Unity 资源包可能包含多个素材。")),
      button(tr("Choose package", "选择安装包"), () => archive.click()));
    if (review && !local) {
      const open = node("details", "source-info");
      open.append(node("summary", "", tr("Open another project or package", "打开其他工程或安装包")), ...body.childNodes);
      body.replaceChildren(reviewTools, open);
    }
    if (!data.empty || local) {
      const form = node("form", "find-file");
      const input = node("input");
      input.type = "search";
      input.value = term;
      input.placeholder = tr("Search this view by file or path", "在当前范围内搜索文件或路径");
      input.setAttribute("aria-label", input.placeholder);
      const go = node("button", "", tr("Find", "查找"));
      form.append(input, go);
      form.onsubmit = event => {
        event.preventDefault();
        term = input.value.trim().toLowerCase();
        details.close();
        showAssets();
      };
      body.prepend(form);
    }
    if (message) body.prepend(node("p", "failure", message));
    if (!details.open) details.showModal();
  }
  const choose = button("", () => localOptions());
  choose.id = "open-project";
  choose.title = review ? tr("Review · Search and filter sources", "审查 · 搜索和筛选素材")
    : tr("Open project or package · Find file", "打开工程或安装包 · 查找文件");
  choose.setAttribute("aria-label", choose.title);
  choose.append(node("span", "", review ? reviewLabel : tr("Open", "打开")));
  const back = button("←", () => {
    if (term) {
      term = "";
      showAssets();
    } else if (local) location.reload();
    else if (activeScene?.source && lastScene !== undefined) showScene(lastScene);
    else if (activeScene?.source && activeScene !== allSources) showScene(choices.indexOf(allSources));
    else localOptions();
  });
  back.id = "back";
  back.title = review ? tr("Back", "返回上一级") : tr("Back to project selection", "返回工程选择");
  back.setAttribute("aria-label", back.title);
  actions.append(choose, back, folder, archive);
  archive.onchange = async () => {
    const file = archive.files[0];
    if (!file) return;
    archive.value = "";
    el("detail-body").textContent = tr("Reading package…", "正在读取安装包…");
    try {
      const ledger = await packageMembers(file);
      if (details.open) openLocal(file.name, ledger.items, ledger);
    } catch (error) {
      if (details.open) localOptions(error.message);
    }
  };
  folder.onchange = () => {
    const files = Array.from(folder.files);
    if (!files.length) return;
    const root = files[0].webkitRelativePath.split("/")[0];
    const prefix = root === "Assets" ? "" : root + "/";
    const rows = [];
    for (const file of files) {
      const path = file.webkitRelativePath.slice(prefix.length);
      if (!path.startsWith("Assets/") || path.endsWith(".meta") || path.split("/").some(part => part.startsWith("."))) continue;
      const ext = path.split(".").pop().toLowerCase();
      const row = {folder:true, path, bytes:file.size, sceneIndices:[], includedBy:[],
        type: folderType(path, file.type)};
      if (/^(bmp|gif|jpe?g|png|webp)$/.test(ext)) row.preview = URL.createObjectURL(file);
      rows.push(row);
    }
    folder.value = "";
    if (!rows.length) {
      localOptions(tr(
        "No Assets files found. Choose a Unity project or its Assets folder.",
        "没有找到素材。请选择 Unity 工程或 Assets 文件夹。"));
      return;
    }
    openLocal(root, rows);
  };

  function openLocal(root, rows, ledger) {
    details.close();
    for (const row of local?.items ?? []) if (row.preview?.startsWith("blob:")) URL.revokeObjectURL(row.preview);
    local = {items: rows.sort((a,b) => b.bytes - a.bytes || a.path.localeCompare(b.path)),
      bytes: ledger?.bytes ?? rows.reduce((n,row) => n + row.bytes, 0), ledger};
    term = "";
    el("title").textContent = el("title").title = root;
    document.title = root + tr(" · Unity assets", " · Unity 素材");
    el("build").textContent = ledger ? tr("Archive", "安装包") : tr("Folder view", "目录视图");
    el("package-label").textContent = ledger ? tr("Package size", "安装包大小") : tr("All Assets files", "Assets 目录文件");
    el("package-size").textContent = size(local.bytes);
    total.hidden = false;
    total.title = number.format(local.bytes) + " B";
    total.onclick = () => {
      el("package-heading").textContent = root;
      const fields = node("dl");
      addField(fields, el("package-label").textContent, exactSize(local));
      if (ledger) {
        addField(fields, tr("Compressed files", "压缩文件"), exactSize({bytes:ledger.compressed}));
        addField(fields, tr("Archive structure", "包结构"), exactSize({bytes:ledger.structure}));
        addField(fields, tr("Measurement", "统计方式"), tr("Cards show complete ZIP entries. One bundle can contain many assets.",
          "卡片列出完整的包内文件。一个资源包可能包含多个素材。"));
      } else {
        addField(fields, tr("Measurement", "统计方式"), tr("All visible Assets files except metadata, including unused files.",
          "统计 Assets 目录下所有可见文件，含未使用的文件，不含元数据。"));
      }
      el("package-body").replaceChildren(fields);
      el("package-dialog").showModal();
    };
    picker.hidden = copy.hidden = true;
    choose.title = tr("Open project or package · Find file", "打开工程或安装包 · 查找文件");
    choose.setAttribute("aria-label", choose.title);
    choose.firstChild.textContent = tr("Open", "打开");
    activeScene = local;
    showAssets();
  }

  kindRules.push(["unity", tr("Unity data", "Unity 数据")], ["code", tr("Libraries and DEX", "程序库与 DEX")],
    ["signatures", tr("Signature files", "签名文件")]);
  if (data.empty) {
    total.hidden = picker.hidden = true;
    localOptions();
  }
  function visible(scope) {
    status.hidden = !term && !scope.textures;
    status.replaceChildren();
    if (scope.textures) status.append(tr(
      "Texture bytes before archive compression · Only textures traced to one source file are shown.",
      "压缩前纹理数据 · 仅显示可明确归属到单个源文件的纹理，不代表安装包大小。"));
    if (!term) return scope.items;
    const rows = scope.items.filter(row => row.path.toLowerCase().includes(term) || row.type.toLowerCase().includes(term));
    status.append(button("×  " + term + " · " + number.format(rows.length) + " · " +
      size(rows.reduce((sum,row) => sum + cardBytes(row), 0)), () => { term = ""; showAssets(); }));
    return rows;
  }
  // Keep thumbnails in the scrolling grid, so a long visit does not pin hundreds of decoded originals.
  function shrinkPreview(asset, image) {
    if (asset.dimensions) return;
    const {naturalWidth:w, naturalHeight:h} = image;
    asset.dimensions = [w, h];
    const scale = Math.min(240 / w, 180 / h);
    if (!w || !h || scale >= 1) return;
    const canvas = node("canvas");
    canvas.width = Math.max(1, Math.round(w * scale));
    canvas.height = Math.max(1, Math.round(h * scale));
    const context = canvas.getContext("2d");
    if (!context) return;
    context.drawImage(image, 0, 0, canvas.width, canvas.height);
    const original = asset.preview;
    asset.preview = image.src = canvas.toDataURL("image/webp", .82);
    URL.revokeObjectURL(original);
  }
  function assessment(asset) {
    const r = asset.review;
    const labels = {
      resized:tr("Resized", "已缩图"), shared:tr("Reused", "已改为共用"), preserve:tr("Keep", "保留"),
      development:tr("Diagnostic", "开发诊断"), inspect:tr("Check use", "待核实")
    };
    if (r.action) return labels[r.action];
    if (r.editor) return tr("Editor", "编辑器原图");
    return r.near4k || r.group || asset.flags.length ? labels.inspect : "";
  }
  function describe(asset) {
    const r = asset.review;
    if (!r) return "";
    return [asset.dimensions.join(" × "), r.group && "#" + r.group, assessment(asset)].filter(Boolean).join(" · ");
  }
  function usage(asset, fields) {
    const r = asset.review;
    const px = dims => dims.slice(0, 2).join(" × ") + " px";
    const status = assessment(asset);
    if (status) addField(fields, tr("Decision", "处理结果"), status);
    if (r.before) addField(fields, tr("Before → after", "优化前 → 优化后"),
      px(r.before) + " · " + size(r.before[2]) + " → " + px(asset.dimensions) + " · " + size(asset.bytes));
    if (r.use) addField(fields, tr("Use", "游戏中的位置"), r.use);
    if (r.zoom) addField(fields, tr("Magnification", "放大逻辑"), r.zoom);
    if (r.peak) addField(fields, tr("Peak display bound", "显示尺寸上界"), px(r.peak));
    if (r.native) addField(fields, tr("Imported", "实际导入尺寸"), px(r.native));
    if (r.proof) addField(fields, tr("Evidence", "核查依据"), r.proof);
    if (r.defaultLimit) addField(fields, tr("Configured limits", "导入上限设置"),
      [tr("Default ", "默认 ") + r.defaultLimit, ...Object.entries(r.overrides ?? {}).map(([t,v]) => t + " " + v)].join(" · ") + " px");
    if (r.group) {
      addField(fields, tr("Match", "重复组"), "#" + r.group + " · " +
        (r.match === "bytes" ? tr("Identical bytes", "文件逐字节相同") : tr("Same decoded RGBA", "解码 RGBA 相同")));
      const peers = node("dd", "review-links");
      for (const other of sources.filter(a => a !== asset && a.review?.group === r.group)) {
        const link = button(other.path, () => {
          details.close();
          openDetails(other);
          details.scrollTop = 0;
        });
        peers.append(link);
      }
      fields.append(node("dt", "", tr("Compare", "对照查看")), peers);
    }
    if (asset.guid) addField(fields, "GUID", asset.guid);
    addField(fields, tr("GUID references", "GUID 引用"), asset.incoming.join("\n") ||
      tr("None in scanned text. Dynamic use is possible.", "文本中未发现，仍可能动态加载。"));
    if (asset.hints.length) addField(fields, tr("Name hints only", "同名线索，需核实"), asset.hints.join("\n"));
    if (r.decodeFailed) addField(fields, tr("Pixels", "像素"), tr("Comparison unavailable", "未完成像素比对"));
    addField(fields, "SHA-256", asset.sha256);
  }
  function detail(asset, fields) {
    if (review && !local && !activeScene.source) {
      if (!asset.flags) return;
      const more = node("details", "source-info");
      const extra = node("dl");
      more.append(node("summary", "", tr("Source review", "源文件审查")), extra);
      fields.after(more);
      fields = extra;
    }
    if (asset.preview) {
      const image = node("img", "detail-image");
      image.src = asset.preview;
      image.alt = fileName(asset);
      image.onerror = () => image.remove();
      fields.before(image);
    }
    if (asset.review) usage(asset, fields);
    if (asset.dimensions && !asset.review?.before) addField(fields, tr("Source dimensions", "源图尺寸"), asset.dimensions.join(" × ") + " px");
    if (asset.flags?.length) addField(fields, tr("Review", "检查项"), asset.flags.map(flag => flags.get(flag)).join(" · "));
    if (asset.textureBytes) {
      addField(fields, tr("Texture before archive compression", "归属此文件的压缩前纹理数据"),
        exactSize({bytes:asset.textureBytes}));
    }
    const bytes = local?.bytes ?? (activeScene?.source ? allSources.bytes : projectBytes);
    addField(fields, asset.group ? tr("Share of package", "占包体") : tr("Share of source total", "占源文件总量"),
      (bytes ? 100 * asset.bytes / bytes : 0).toFixed(2) + "%");
  }
  function summary(fields, rows = assets, bytesTotal = projectBytes, stamp = data.capturedAt) {
    const ipa = data.ipa;
    if (ipa) {
      addField(fields, tr("Recorded iOS package", "已记录的 iOS 安装包"), "IPA · " + exactSize(ipa));
      addField(fields, tr("TestFlight build", "TestFlight 构建"), ipa.version + " (" + ipa.build + ") · " + ipa.date);
      addField(fields, tr("Evidence", "记录来源"), tr("The upload receipt measures an earlier IPA. The grid uses a separate Unity scan.",
        "上传记录显示此前的完整 IPA 大小。下方素材来自另一次 Unity 扫描。"));
      addField(fields, "SHA-256", ipa.sha256);
    }
    if (data.content) {
      const content = data.content;
      if (content.archiveBytes) addField(fields, data.target + tr(" content archives", " 内容归档文件"),
        exactSize({bytes:content.archiveBytes}));
      addField(fields, tr("Texture data before compression", "压缩前纹理数据"), exactSize({bytes:content.textureBytes}));
      if (content.unassignedBytes) addField(fields, tr("Without one source", "其中无法唯一归属"),
        exactSize({bytes:content.unassignedBytes}));
      addField(fields, tr("How to read this", "查看方式"), tr(
        "These measurements cover the local Addressables content directory only. Select Textures before compression in the scene menu to inspect individual files. Source sizes follow.",
        "以上数据仅统计本地 Addressables 内容目录。可在场景菜单选「压缩前纹理」逐项查看。下方按源文件统计。"));
    }
    addField(fields, tr("Scan date", "扫描日期"), new Date(stamp).toLocaleString(locale));
    const buckets = new Map();
    for (const asset of rows) {
      const id = kindOf(asset);
      buckets.set(id, (buckets.get(id) ?? 0) + asset.bytes);
    }
    for (const [id, bytes] of [...buckets].sort((a,b) => b[1] - a[1])) {
      addField(fields, kindRules.find(rule => rule[0] === id)[1],
        size(bytes) + " · " + (bytesTotal ? 100 * bytes / bytesTotal : 0).toFixed(1) + "%");
    }
  }
  return {select, visible, shrinkPreview, detail, summary, describe};
}
