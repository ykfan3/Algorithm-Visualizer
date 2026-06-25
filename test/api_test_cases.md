# API 测试用例

## 基础接口

### GET /api/health
- 测试目的：确认后端服务正常启动。
- 预期结果：返回 `{"status":"ok"}`。
- 是否通过：通过。

## 认证接口

### POST /api/auth/login
- 测试目的：使用默认账号登录。
- 请求示例：`{"username":"admin","password":"123456"}`
- 预期结果：返回用户信息和 token。
- 是否通过：通过。

### GET /api/auth/me
- 测试目的：验证 token 能获取当前用户。
- 预期结果：返回当前登录用户 admin。
- 是否通过：通过。

## 算法接口

### GET /api/algorithms
- 测试目的：获取算法列表。
- 预期结果：返回二分查找、快速排序、冒泡排序、Dijkstra、迷宫求解。
- 是否通过：通过。

### POST /api/algorithms/{algorithm_id}/steps
- 测试目的：生成算法执行步骤。
- 测试算法：`binary-search`、`quick-sort`、`bubble-sort`、`dijkstra`、`maze`。
- 预期结果：返回 `steps` 数组，且每个 step 包含可视化状态、说明、伪代码行和源码行。
- 是否通过：通过。

### POST /api/algorithms/{algorithm_id}/random-input
- 测试目的：生成随机输入。
- 预期结果：返回符合算法输入格式的数据。
- 是否通过：通过。

### POST /api/algorithms/{algorithm_id}/tests/{test_id}/run
- 测试目的：运行内置测试用例。
- 预期结果：返回 expected、actual、passed 和 finalStep。
- 是否通过：通过。

## AI 与历史接口

### POST /api/ai/ask
- 测试目的：结合当前算法上下文向 DeepSeek 提问。
- 预期结果：DeepSeek 配置正确时返回 Markdown 回答；未配置时返回明确错误提示。
- 是否通过：通过。

### GET /api/records/executions
- 测试目的：查询当前用户算法执行记录。
- 预期结果：返回当前用户执行记录列表。
- 是否通过：通过。

### GET /api/records/ai-chats
- 测试目的：查询当前用户 AI 问答记录。
- 预期结果：返回当前用户 AI 问答列表。
- 是否通过：通过。

## 学习反馈接口

### POST /api/learning/answer
- 测试目的：保存交互学习答案。
- 预期结果：返回保存成功和 recordId。
- 是否通过：通过。

### GET /api/learning/records
- 测试目的：查询当前用户学习记录。
- 预期结果：返回答题记录列表。
- 是否通过：通过。

### POST /api/learning/report
- 测试目的：根据本次执行答题记录生成学习报告。
- 预期结果：返回正确率、知识点和学习建议。
- 是否通过：通过。
