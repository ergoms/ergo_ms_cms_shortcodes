<script setup>
import { ArrowDown, ArrowUp, ChevronRight, GripVertical, Trash2 } from 'lucide-vue-next'

defineOptions({ name: 'EditorTree' })
defineProps({ nodes: { type: Array, required: true }, selected: String })
const emit = defineEmits(['select', 'remove', 'shift', 'move'])

function drag(event, uid) {
  event.dataTransfer.effectAllowed = 'move'
  event.dataTransfer.setData('text/plain', uid)
}

function drop(event, node) {
  const uid = event.dataTransfer.getData('text/plain')
  if (uid) emit('move', uid, node.uid, node.allow_children && event.shiftKey)
}
</script>

<template>
  <ul class="cms-tree">
    <li v-for="(node, index) in nodes" :key="node.uid">
      <div class="cms-tree-row" :class="{ selected: node.uid === selected }" draggable="true"
        @dragstart.stop="drag($event, node.uid)" @dragover.prevent @drop.stop.prevent="drop($event, node)">
        <GripVertical class="cms-grip" :size="15" aria-hidden="true" />
        <button type="button" class="cms-tree-label" :aria-pressed="node.uid === selected" @click="emit('select', node.uid)">
          <ChevronRight v-if="node.allow_children" :size="14" aria-hidden="true" />
          <span>{{ node.extra_data?.text || node.template_name }}</span>
        </button>
        <div class="cms-tree-controls">
          <button type="button" class="btn btn-outline-secondary cms-icon-button" :disabled="index === 0"
            aria-label="Переместить блок вверх" @click="emit('shift', nodes, index, -1)"><ArrowUp :size="14" /></button>
          <button type="button" class="btn btn-outline-secondary cms-icon-button" :disabled="index === nodes.length - 1"
            aria-label="Переместить блок вниз" @click="emit('shift', nodes, index, 1)"><ArrowDown :size="14" /></button>
          <button type="button" class="btn btn-outline-secondary cms-icon-button" aria-label="Удалить блок"
            @click="emit('remove', nodes, index)"><Trash2 :size="14" /></button>
        </div>
      </div>
      <EditorTree v-if="node.children?.length" :nodes="node.children" :selected="selected"
        @select="emit('select', $event)" @remove="(...args) => emit('remove', ...args)"
        @shift="(...args) => emit('shift', ...args)" @move="(...args) => emit('move', ...args)" />
    </li>
  </ul>
</template>

<style scoped>
.cms-tree { list-style: none; margin: 0; padding: 0; }
.cms-tree .cms-tree { padding-left: 10px; margin-left: 8px; border-left: 1px solid var(--cms-border); }
.cms-tree-row { display: flex; align-items: center; gap: 5px; padding: 5px; border: 1px solid var(--cms-border); border-radius: 8px; margin-bottom: 5px; background: var(--cms-surface); }
.cms-tree-row.selected { border-color: var(--cms-accent); background: #3158cf0e; }
.cms-grip { color: var(--cms-muted); cursor: grab; flex: none; }
.cms-tree-label { display: flex; align-items: center; gap: 4px; min-width: 0; flex: 1; padding: 3px; text-align: left; background: transparent; border: 0; color: var(--cms-text); font-size: .83rem; font-weight: 620; }
.cms-tree-label span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.cms-tree-controls { display: flex; gap: 2px; }
.cms-tree-controls button { width: 24px; height: 25px; border: 0; }
</style>
