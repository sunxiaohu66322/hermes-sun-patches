# 孙小虎 Hermes v0.20 个性化升级补丁

> 最后更新: 2026-08-05
> 基于版本: Hermes Agent v0.20.0 (2026.8.3)

## 补丁清单

### 1. 多Agent智能路由系统
- claude_client.py (600行) - 鲁班进程池传输层(8槽位并行)
- codex_client.py (396行) - 墨工Codex CLI传输层
- runtime_provider.py - luban/mogong凭证解析
- delegate_tool.py - 智能路由+Agent Channel通知

### 2. 四层漏斗式记忆系统 (替代v0.20原生平面记忆)
- funnel-memory/__init__.py - MemoryProvider适配器
- L0铁律(SOUL.md/MEMORY.md) -> L1速查(memories/*.md) -> L2详情(101:8791) -> L3归档
- 自动衰减下放、引用计数提升、会话结束提炼
- on_pre_compress: 压缩前提炼关键信息
- on_delegation: 子Agent任务结果记录
- prefetch: 每轮对话前从L2向量库检索

### 3. MoA多模型并行 (v0.20原生)
- default preset: deepseek-v4-pro + qwen-3.5 -> glm-5.2聚合
- deep_review preset: +glm-5.2 三模型并行

### 4. Learn自学习系统 (v0.20原生)
- auto_mode: true - 后台记录使用习惯
- auto_distill: true - 对话规则自动固化为技能

### 5. Orchestrator嵌套委派 (v0.20原生)
- max_spawn_depth: 3 (3层嵌套)
- max_concurrent_children: 8

## 安装方法
cd ~/hermes-agent
git apply sun-custom-patches.diff
cp -r funnel-memory/ ~/.hermes/plugins/
cp files/*.py plugins/model-providers/对应目录/
cat sun-config-snippet.yaml >> ~/.hermes/config.yaml
hermes restart

## 升级后恢复
git stash && git branch pre-upgrade-backup
pip install -U hermes-agent
git stash pop
