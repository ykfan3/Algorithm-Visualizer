# 项目结构说明

```text
.
├── index.html
├── package.json
├── README.md
├── CODEX_CONSTRAINTS.md
├── docs/
│   ├── PROJECT_STRUCTURE.md
│   └── TECH_STACK.md
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── src/
│       ├── api/
│       ├── components/
│       ├── styles/
│       ├── types/
│       ├── visualizers/
│       ├── App.vue
│       └── main.ts
└── backend/
│   ├── requirements.txt
│   ├── README.md
│   └── app/
│       ├── main.py
│       ├── schemas.py
│       ├── routers/
│       └── services/
```

说明：前一次纯前端静态版本已不再作为主入口，当前以 `frontend/` 和 `backend/` 为准。

## 前端职责

| 模块 | 职责 |
| --- | --- |
| `frontend/src/api/` | 请求后端算法 API |
| `frontend/src/types/` | 算法元信息、执行步骤、测试结果类型 |
| `frontend/src/components/` | 工具栏、信息面板、伪代码、代码、变量、日志、测试、结果 |
| `frontend/src/visualizers/` | 左侧过程可视化组件 |
| `frontend/src/styles/app.css` | 统一工作台样式 |
| `frontend/src/App.vue` | 页面状态、播放控制和模块组合 |

## 后端职责

| 模块 | 职责 |
| --- | --- |
| `backend/app/main.py` | FastAPI 应用入口和 CORS 配置 |
| `backend/app/routers/algorithms.py` | 算法相关 API 路由 |
| `backend/app/services/algorithm_catalog.py` | 算法元信息、伪代码、代码模板和测试用例 |
| `backend/app/services/binary_search.py` | 二分查找输入校验、随机输入、步骤生成和测试判断 |
| `backend/app/schemas.py` | API 请求模型 |

## 当前完成状态

1. 已搭建前后端分离目录。
2. 前端已实现统一算法工作台。
3. 后端已提供算法列表、算法详情、随机输入、步骤生成、测试运行 API。
4. 二分查找已完成端到端闭环。
5. 快速排序、Dijkstra 和迷宫求解暂以元信息占位，后续阶段继续实现。
