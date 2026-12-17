/* Keep platform membership independent of scene attribution. */
function platformFilters() {
  const filters = [];
  function add(scope, name, items) {
    if (items.length || scope === "all") {
      filters.push({scope, name, items, bytes: items.reduce((sum, a) => sum + a.bytes, 0)});
    }
  }
  add("all", data.target + tr(" · All assets", " · 全部素材"), assets);
  const outputs = (delivery?.files ?? []).map(f => ({
    path:f.name, type:f.role === "bundle" ? "AssetBundle" : tr("Build file", "构建文件"),
    bytes:f.bytes, group:"other", sceneIndices:[], includedBy:[], output:f
  })).sort((a, b) => b.bytes - a.bytes);
  add("outputs", tr("Build files", "全部构建文件"), outputs);
  add("bundles", tr("Bundle files", "所有分包文件"), outputs.filter(a => a.output.role === "bundle"));
  for (const [name, paths] of Object.entries(delivery?.sections ?? {})) {
    const members = new Set(paths);
    add("section:" + name, name, assets.filter(a => members.has(a.path)));
  }
  const via = route => assets.filter(a => a.includedBy.includes(route));
  add("resources", "Resources", via("resources"));
  add("addressables", "Addressables", assets.filter(a => a.includedBy.some(s => s.endsWith("-addressables"))));
  add("local", tr("Local bundles", "本地分包"), via("local-addressables"));
  add("remote", tr("Remote bundles", "远程分包"), via("remote-addressables"));
  add("streaming", "StreamingAssets", via("streaming-assets"));
  add("settings", tr("Player settings", "构建设置"), via("player-settings"));
  add("packed", tr("In BuildReport", "有包内记录"), assets.filter(a => packedSize(a) != null));
  add("unassigned", tr("No scene assigned", "无场景归属"), assets.filter(a => !sceneIndices(a).length));
  return filters;
}

function platformGroups(rows, byKind) {
  const remaining = new Map(rows.map(a => [a.path, a]));
  const sections = [];
  for (const [name, paths] of Object.entries(delivery?.sections ?? {})) {
    const items = [];
    for (const path of paths) {
      if (!remaining.has(path)) continue;
      items.push(remaining.get(path));
      remaining.delete(path);
    }
    if (items.length) sections.push({id: "section-" + sections.length, name, items, rendered: 0});
  }
  for (const group of byKind.values()) {
    group.items = group.items.filter(a => remaining.has(a.path));
    if (group.items.length) sections.push(group);
  }
  return sections;
}

function platformToolbar(actions, picker, select) {
  document.body.classList.add("platform-review");
  const input = node("input");
  input.type = "search";
  input.placeholder = tr("Name, path or group", "搜索文件、路径或分组");
  input.setAttribute("aria-label", tr("Search assets", "搜索素材"));
  input.oninput = showAssets;
  actions.insertBefore(input, picker);
  const bar = node("div", "platform-stats");
  const count = node("strong");
  count.setAttribute("aria-live", "polite");
  bar.append(count);
  document.querySelector(".summary").after(bar);
  const files = delivery?.files ?? [];
  const total = rows => rows.reduce((n, f) => n + f.bytes, 0);
  const core = files.filter(f => ["data", "wasm", "framework.js"].includes(f.role));
  const local = files.filter(f => f.role === "bundle" && f.location === "site");
  const remote = files.filter(f => f.role === "bundle" && f.location === "remote");
  const other = files.filter(f => f.role === "other");
  const label = tr("WebGL build", "WebGL 总包");
  if (delivery) {
    el("build").textContent = data.profile || data.target;
    el("package-label").textContent = label;
    el("package-size").textContent = size(total(files));
    el("package-info").title = tr("View all build files", "查看全部构建文件");
    el("package-heading").textContent = label + " · " + size(total(files));
    for (const [title, rows] of [[tr("Core", "首包核心"), core], [tr("Local bundles", "本地分包"), local],
      [tr("Remote bundles", "远程分包"), remote], [tr("Other", "其他"), other]]) {
      if (rows.length) bar.append(node("span", "", title + " " + size(total(rows))));
    }
    bar.append(node("span", "legend", tr("Pack = before download compression · Src = source",
      "包内为整包压缩前记录 · 源为原文件")));
  } else {
    el("package-label").textContent = tr("Source only", "仅源文件");
    if (data.buildChanged) bar.append(node("span", "", tr("Files changed. Rebuild to measure.", "源文件已变动，请重新构建后查看包体。")));
  }

  function visible(scope) {
    const query = input.value.trim().toLowerCase();
    const rows = (scope?.items ?? []).filter(a => !query ||
      [a.path, a.type, ...a.includedBy, ...(a.output?.entries ?? []), delivery?.keywords?.[a.path], ...(delivery?.groups?.[a.path] ?? [])]
        .join(" ").toLowerCase().includes(query));
    count.textContent = number.format(rows.length) + tr(" files · ", " 项 · ") + (rows[0]?.output
      ? size(total(rows)) : number.format(rows.filter(a => kindOf(a) === "images").length) + tr(" images", " 张图"));
    return rows;
  }

  function summary(fields) {
    if (!delivery) return;
    addField(fields, tr("All output files", "全部构建产物"), scopeSize({bytes:total(files), count:files.length}));
    addField(fields, tr("Core", "首包核心"), exactSize({bytes:total(core)}));
    for (const f of core) addField(fields, f.name, exactSize(f));
    for (const [label, rows] of [[tr("Local bundles", "本地分包"), local], [tr("Remote bundles", "远程分包"), remote],
      [tr("Other output", "其他产物"), other]]) {
      if (rows.length) addField(fields, label, scopeSize({bytes:total(rows), count:rows.length}));
    }
    addField(fields, tr("Download scope", "下载范围"), tr(
      "The core consists of data, Wasm and framework. The full output includes the loader, catalogs and on-demand bundles. Network traffic varies with loading and cache.",
      "首包核心含 data、Wasm 和 framework。总包还含加载器、目录、按需分包等。实际下载量随加载时机和缓存变化。"));
    addField(fields, tr("Per-file attribution", "卡片大小"), tr(
      "Pack sums direct Unity records before outer compression. Shared atlases belong to their own records. Src shows the source file when no direct record exists.",
      "包内只合计 Unity 直接归到该路径的记录，整包压缩前计量。共享图集单独统计。没有直接记录时，卡片标注源文件大小。"));
    if (delivery.unmappedBundles) addField(fields, tr("Bundle coverage", "分包覆盖"),
      number.format(delivery.unmappedBundles) + tr(" bundle(s) counted by file only. No matching layout for per-asset sizes.",
        " 个分包没有匹配的布局记录，已按成品计算大小，未分摊到单项素材。"));
    const listing = node("details", "output-files");
    listing.append(node("summary", "", tr("View every build file", "查看全部构建文件") + " · " + files.length));
    const table = node("dl");
    for (const item of [...files].sort((a, b) => b.bytes - a.bytes)) {
      addField(table, exactSize(item), item.name);
    }
    listing.append(table);
    fields.append(listing);
  }

  function detail(asset, fields) {
    showPreview(asset, fields);
    if (!delivery || asset.output) return;
    if (packedSize(asset) != null) {
      addField(fields, tr("Packed before outer compression", "包内直接记录 · 整包压缩前"), exactSize({bytes:packedSize(asset)}));
      if (hasAtlas(asset)) {
        addField(fields, tr("Shared texture", "共享贴图"), tr(
          "This is the direct record. Open the linked atlas to see its shared texture size.",
          "这里只计入该路径的直接记录。点击下方关联图集，可查看共享贴图的包内大小。"));
      } else {
        addField(fields, tr("Attribution", "计量范围"), tr("Direct records only. Shared atlases have their own records.",
          "只统计这个路径的直接记录。若使用共享图集，贴图大小记在图集名下。"));
      }
    } else {
      addField(fields, tr("Packed size", "包内大小"), tr("No separate record. Source bytes shown.", "没有单独的包内记录，卡片显示源文件大小。"));
    }
    const memberships = delivery.groups?.[asset.path];
    if (memberships?.length) addField(fields, tr("Groups", "所属分组"), memberships.join("\n"));
    const peers = delivery.related?.[asset.path] ?? [];
    if (peers.length) {
      const links = node("dd", "related-files");
      fields.append(node("dt", "", tr("Related assets", "关联素材")), links);
      for (const path of peers) {
        const peer = assets.find(a => a.path === path);
        if (!peer) continue;
        const link = node("button", "", fileName(peer));
        link.title = path;
        link.onclick = () => openDetails(peer);
        links.append(link);
      }
    }
  }
  return {select, visible, summary, detail};
}
