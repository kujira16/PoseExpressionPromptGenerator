// Adds "+" / "-" buttons to the Pose & Expression Prompt node so that pose,
// expression and light dropdowns can be added or removed.
//
// The Python node always declares every slot (pose_1..pose_4 etc.). This
// script only shows or hides them and keeps the hidden *_count widgets in
// sync. The Python side reads only the first *_count slots, so hidden slots
// never reach the prompt.

import { app } from "../../../scripts/app.js";

const POSE_GROUP = { label: "pose", count: "pose_count", max: 4, slot: (i) => [`pose_${i}`] };
const EXPRESSION_GROUP = {
  label: "expression",
  count: "expression_count",
  max: 3,
  slot: (i) => [`expression_${i}`],
};
const LIGHT_GROUP = {
  label: "light",
  count: "light_count",
  max: 3,
  slot: (i) => [`light_${i}_position`, `light_${i}_quality`],
};

// Which "+" groups each node has.
const NODE_GROUPS = {
  PoseExpressionPrompt: [POSE_GROUP, EXPRESSION_GROUP, LIGHT_GROUP],
  PoseExpressionPerson: [POSE_GROUP, EXPRESSION_GROUP],
  MultiPersonPrompt: [LIGHT_GROUP],
};

function findWidget(node, name) {
  return node.widgets?.find((w) => w.name === name);
}

function setHidden(widget, hidden) {
  if (!widget) return;
  widget.hidden = hidden;
  // Older frontends ignore `hidden`; a zero-height size hides the row there.
  if (hidden) {
    if (!("__pepComputeSize" in widget)) widget.__pepComputeSize = widget.computeSize;
    widget.computeSize = () => [0, -4];
  } else if ("__pepComputeSize" in widget) {
    if (widget.__pepComputeSize) widget.computeSize = widget.__pepComputeSize;
    else delete widget.computeSize;
    delete widget.__pepComputeSize;
  }
}

function clampCount(group, value) {
  const n = Number.parseInt(value, 10);
  if (Number.isNaN(n)) return 1;
  return Math.max(1, Math.min(group.max, n));
}

function setWidgetValue(node, widget, value) {
  if (typeof widget.setValue === "function") {
    widget.setValue(value, { node, canvas: app.canvas });
  } else {
    widget.value = value;
    widget.callback?.(value, app.canvas, node);
  }
}

function refresh(node, GROUPS) {
  for (const group of GROUPS) {
    const countWidget = findWidget(node, group.count);
    if (!countWidget) continue;
    setHidden(countWidget, true);
    const count = clampCount(group, countWidget.value);
    for (let i = 1; i <= group.max; i++) {
      for (const name of group.slot(i)) setHidden(findWidget(node, name), i > count);
    }
  }
  const size = node.computeSize();
  node.setSize([Math.max(node.size[0], size[0]), size[1]]);
  node.setDirtyCanvas?.(true, true);
  app.graph?.setDirtyCanvas?.(true, true);
}

function changeCount(node, GROUPS, group, delta) {
  const countWidget = findWidget(node, group.count);
  if (!countWidget) return;
  const current = clampCount(group, countWidget.value);
  const next = clampCount(group, current + delta);
  if (next === current) return;
  if (delta < 0) {
    // Reset the slot being removed so it does not come back with an old value.
    for (const name of group.slot(current)) {
      const w = findWidget(node, name);
      if (w) setWidgetValue(node, w, "none");
    }
  }
  setWidgetValue(node, countWidget, next);
  refresh(node, GROUPS);
}

function addButtons(node, GROUPS) {
  for (const group of GROUPS) {
    const lastSlot = group.slot(group.max).at(-1);
    const anchor = findWidget(node, lastSlot);
    if (!anchor) continue;

    const plus = node.addWidget("button", `＋ add ${group.label}`, null, () => changeCount(node, GROUPS, group, +1), {
      serialize: false,
    });
    const minus = node.addWidget("button", `－ remove ${group.label}`, null, () => changeCount(node, GROUPS, group, -1), {
      serialize: false,
    });
    for (const b of [plus, minus]) b.serialize = false;

    // Move the two buttons right below the group's last slot.
    // (Reorders the same array in place; the widgets stay on the node.)
    for (const b of [plus, minus]) {
      const idx = node.widgets.indexOf(b);
      if (idx >= 0) node.widgets.splice(idx, 1);
    }
    const at = node.widgets.indexOf(anchor) + 1;
    node.widgets.splice(at, 0, plus, minus);
  }
}

app.registerExtension({
  name: "PoseExpressionPromptGenerator.AddButtons",

  async beforeRegisterNodeDef(nodeType, nodeData) {
    const GROUPS = NODE_GROUPS[nodeData.name];
    if (!GROUPS) return;

    const onNodeCreated = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function () {
      const result = onNodeCreated?.apply(this, arguments);
      addButtons(this, GROUPS);
      for (const group of GROUPS) {
        const countWidget = findWidget(this, group.count);
        if (!countWidget) continue;
        const cb = countWidget.callback;
        countWidget.callback = (...args) => {
          const r = cb?.apply(countWidget, args);
          refresh(this, GROUPS);
          return r;
        };
      }
      refresh(this, GROUPS);
      return result;
    };

    const onConfigure = nodeType.prototype.onConfigure;
    nodeType.prototype.onConfigure = function () {
      const result = onConfigure?.apply(this, arguments);
      // Saved workflows restore *_count after creation, so re-apply visibility.
      requestAnimationFrame(() => refresh(this, GROUPS));
      return result;
    };
  },
});
