<template>
  <div class="extensions-view extension-page-root">
    <PageHeader
      title="智能体扩展"
      :loading="toolsRef?.loading || false"
      :show-border="true"
      aria-label="智能体扩展视图"
    />

    <div class="extensions-content">
      <div class="tab-panel">
        <ToolsCardList ref="toolsRef" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import ToolsCardList from '@/components/extensions/ToolsCardList.vue'
import PageHeader from '@/components/shared/PageHeader.vue'

const toolsRef = ref(null)
</script>

<style scoped lang="less">
@import '@/assets/css/extensions.less';

.extensions-view {
  .extensions-content {
    flex: 1;
    min-height: 0;
    overflow: hidden;

    .tab-panel {
      height: 100%;
      min-height: 0;
      overflow-y: auto;
    }
  }
}
</style>
