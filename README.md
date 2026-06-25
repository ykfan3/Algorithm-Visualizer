# 算法过程可视化系统

## 1. 项目简介

《算法过程可视化系统》是一个面向数据结构、算法课程和程序设计课程学习场景的算法过程可视化平台。系统的重点不是只输出算法最终结果，而是通过内置算法模板生成标准化执行步骤 `steps`，并在前端同步展示可视化过程、伪代码高亮、源代码高亮、步骤说明、AI 问答和交互式学习反馈。

本系统不是在线代码编辑器，不支持用户任意输入代码并运行，也不执行用户任意代码。右侧 Code 区域仅用于展示内置算法模板和当前高亮代码行，算法执行过程由后端按照固定算法逻辑生成步骤数据。

当前系统采用前后端分离架构：前端负责页面展示、用户交互和算法可视化，后端负责算法步骤生成、输入校验、用户认证、数据库持久化、DeepSeek AI 代理和学习反馈记录。

## 2. 技术栈与版本说明

### 前端

- Vue 3
- Vite
- TypeScript
- Node.js：当前本机版本为 Node.js v24.14.1
- 建议版本：Node.js 18 及以上版本

### 后端

- Python：当前本机版本为 Python 3.14.3
- FastAPI
- Uvicorn
- SQLite
- 建议版本：Python 3.10 及以上版本

### 外部服务

- DeepSeek API

说明：本项目不是 C/C++/Java 控制台项目，不使用 C99/GCC 或 Java 17 作为主要编译环境。前端 TypeScript 会通过 Vite 构建为浏览器可运行的 JavaScript，后端使用 Python 运行 FastAPI 服务。

## 3. 项目目录结构

```text
.
├── README.md                  项目运行、提交和 AI 辅助开发说明
├── 系统说明.md                当前系统功能与模块说明
├── run.ps1                    一键启动/重启前后端脚本
├── package.json               根目录 npm 脚本
├── .env.example               环境变量示例，不包含真实密钥
├── frontend/
│   ├── src/                   前端页面、组件、可视化模块、API 调用和类型定义
│   └── package.json           前端依赖和构建脚本
├── backend/
│   ├── app/                   FastAPI 后端、算法步骤生成、认证、AI 代理和数据库操作
│   └── requirements.txt       后端依赖说明
├── test/                      测试用例、接口测试说明和人工测试记录
└── docs/                      项目结构和技术栈补充文档
```

主要源码目录：

- `frontend/src/`：前端源码目录，包含页面组件、算法可视化组件、API 请求封装和类型定义。
- `backend/app/`：后端源码目录，包含 FastAPI 路由、算法服务、认证服务、数据库初始化、AI 代理和学习反馈逻辑。
- `test/`：测试说明目录，包含算法测试用例、API 测试说明和人工测试记录。
- `README.md`：项目运行、提交和说明文档。

## 4. 安装与启动方式

首次运行需要安装依赖：

```powershell
npm install --prefix frontend
python -m pip install -r backend\requirements.txt
```

推荐一键启动：

```powershell
.\run.ps1
```

如果修改了后端代码、算法目录或 `.env` 后页面没有变化，说明旧服务进程仍在运行，可以使用重启模式：

```powershell
.\run.ps1 -Restart
```

也可以通过 npm 脚本启动：

```powershell
npm run dev
npm run backend:dev
npm run frontend:dev
```

前端构建命令：

```powershell
npm run frontend:build
```

启动成功后访问：

```text
前端：http://127.0.0.1:5173/
后端：http://127.0.0.1:8000/
健康检查：http://127.0.0.1:8000/api/health
```

## 5. 默认账号

系统进入工作台前需要登录，默认账号为：

```text
用户名：admin
密码：123456
```

登录后，算法执行记录、AI 问答记录和学习反馈记录会关联到当前用户。

## 6. GitHub 仓库说明

项目代码已使用 Git 进行版本管理，并上传至 GitHub 远程仓库：

```text
https://github.com/ykfan3/Algorithm-Visualizer.git
```

提交前请确认 `.env`、数据库文件、日志文件、依赖目录和 IDE 临时文件没有被提交。

## 7. 已实现主要功能

### 7.1 统一算法工作台

系统登录后进入统一工作台，所有算法共用同一套界面结构，包括：

- 算法选择下拉框；
- 播放、暂停、上一步、下一步、重置；
- 速度控制；
- 学习模式开关；
- 左侧 Visualization 可视化区域；
- 右侧 Input 与 Pseudocode / Code 面板；
- 当前步骤说明和历史步骤查看；
- DeepSeek AI 问答入口。

### 7.2 已实现算法

当前系统已实现 5 个算法模块：

| 算法类型 | 算法 | 说明 |
| --- | --- | --- |
| 查找算法 | 二分查找 | 展示 left、mid、right、查找区间和目标比较 |
| 排序算法 | 快速排序 | 展示 pivot、左右指针、交换和递归区间 |
| 排序算法 | 冒泡排序 | 展示相邻比较、交换、尾部有序区间和提前结束 |
| 图算法 | Dijkstra 最短路径 | 展示起点、终点、墙体、frontier、visited 和最短路径 |
| 回溯/搜索 | 迷宫求解 | 支持 DFS/BFS，展示访问、回溯、死路和最终路径 |

每个算法均提供 3 条测试用例，覆盖正常、边界或特殊场景。

### 7.3 steps 驱动机制

系统采用 `steps` 驱动的算法可视化机制：

1. 后端根据算法逻辑和输入数据生成完整执行步骤；
2. 每个 step 记录当前数据状态、关键变量、伪代码行、源代码行、说明文本和结果状态；
3. 前端只保存 steps 数组和当前 stepIndex；
4. 播放、暂停、上一步、下一步和重置只改变当前 stepIndex；
5. 页面根据当前 step 同步渲染可视化、伪代码高亮、源代码高亮和文字说明。

这种设计避免了前端重复实现算法逻辑，也保证不同算法可以复用统一工作台。

### 7.4 输入、随机生成和测试用例

右侧 Input 区支持：

- 手动输入数据；
- 随机生成数据；
- 测试用例下拉选择；
- Apply 后重新生成 steps；
- 输入合法性校验；
- 测试结果说明。

### 7.5 DeepSeek AI 问答

系统已接入 DeepSeek API，前端通过后端代理调用 AI，浏览器不会直接暴露 API Key。AI 请求会结合当前算法、当前输入、当前 step 和用户问题，使回答尽量贴合当前算法执行上下文。

配置示例：

```env
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_MODEL=deepseek-v4-flash
DEEPSEEK_BASE_URL=https://api.deepseek.com
```

`.env` 修改后需要重启后端：

```powershell
.\run.ps1 -Restart
```

### 7.6 SQLite 数据库与历史记录

系统使用 SQLite 保存：

- 用户账号信息；
- 登录会话 token；
- 算法执行记录；
- DeepSeek AI 问答记录；
- 交互式学习答题记录。

默认数据库路径：

```text
backend/data/algorithm_vision_app.db
```

历史记录弹窗支持查看：

- 执行记录；
- AI 问答；
- 学习记录。

### 7.7 交互式学习反馈

系统在关键算法步骤中加入可选 `question` 字段。学习模式开启时，如果当前 step 带有问题，自动播放会暂停并弹出学习题。用户提交答案后，系统会判断正确性、显示解释和知识点，并保存学习记录。

学习模式可以通过顶部按钮一键开启或关闭：

- 开启：适合课堂互动和自测；
- 关闭：适合快速演示算法过程，不弹题、不打断播放。

## 8. 后端 API 概览

```text
GET  /api/health
GET  /api/algorithms
GET  /api/algorithms/{algorithm_id}
POST /api/algorithms/{algorithm_id}/steps
POST /api/algorithms/{algorithm_id}/random-input
POST /api/algorithms/{algorithm_id}/tests/{test_id}/run

POST /api/auth/register
POST /api/auth/login
GET  /api/auth/me
POST /api/auth/logout

POST /api/ai/ask
GET  /api/records/executions
GET  /api/records/ai-chats

POST /api/learning/answer
GET  /api/learning/records
POST /api/learning/report
```

## 9. 测试说明

测试说明位于 `test/` 目录：

- `test/README.md`：测试范围说明；
- `test/algorithm_test_cases.md`：五个算法的测试用例；
- `test/api_test_cases.md`：主要后端 API 测试说明；
- `test/manual_test_record.md`：人工测试记录。

提交前至少执行：

```powershell
npm run frontend:build
```

并建议通过页面人工确认：登录、五个算法选择和运行、steps 生成、可视化、伪代码高亮、源代码高亮、DeepSeek AI、学习反馈和历史记录均正常。

## 10. 小组分工与 AI 辅助开发说明

### 10.1 小组成员实际分工

本项目源代码和文档整理结合个人开发日志进行说明，主要分工如下：

| 成员 | 学号 | 主要职责 | 对应代码/功能 |
| --- | --- | --- | --- |
| 于凯帆 | 2024006978 | 组长，项目规划、核心框架、前后端整合、数据库、登录、DeepSeek AI、学习反馈、最终联调与答辩 | `frontend/src/App.vue`、`backend/app/main.py`、认证、记录、AI、学习反馈、系统文档 |
| 李佳新 | 2024006977 | 系统页面设计、统一工作台布局、图算法/搜索过程展示、DFS/BFS 过程整理 | 前端布局、`DijkstraVisualizer.vue`、`MazeVisualizer.vue`、图/迷宫状态展示说明 |
| 罗睿智 | 2024006980 | 查找算法模块、二分查找过程拆解、测试数据准备和查找算法文档 | `binary_search.py`、二分查找伪代码、步骤字段、测试用例 |
| 郭昊 | 2024006982 | 排序算法模块与测试资料整理，重点负责冒泡排序过程拆解和测试说明 | `bubble_sort.py`、排序测试用例、冒泡排序步骤说明 |

快速排序、Dijkstra、迷宫求解等模块在最终系统整合阶段由组长结合小组成员提供的伪代码、步骤拆解思路和测试反馈完成统一接入，并由小组共同联调验证。

### 10.2 AI 辅助开发说明

本项目开发过程中使用 Codex 辅助完成了部分代码生成、结构重构、问题排查和文档整理工作。AI 主要参与了前端组件初稿、后端接口初稿、算法步骤拆解思路、测试用例说明、README 初稿生成和部分调试建议等环节。

小组成员没有直接照搬 AI 输出，而是结合课程设计要求和实际运行结果进行了人工审查、修改、联调和测试。个人开发日志中记录了各成员对 AI 输出的人工筛选和修订过程：

- 于凯帆对系统边界、前后端架构、steps 结构、数据库表、AI 提示词和学习反馈流程进行了人工整合与最终确认；
- 李佳新对页面布局、图算法展示、DFS/BFS 伪代码和搜索状态说明进行了人工筛选与界面联调；
- 罗睿智对二分查找伪代码、left/mid/right 指针状态、查找失败和边界测试进行了人工核对；
- 郭昊对冒泡排序伪代码、比较/交换/提前结束步骤和排序测试资料进行了人工修订。

因此，AI 在本项目中主要承担辅助开发和辅助整理作用，最终提交的代码与文档以小组人工修改、测试和确认后的版本为准。
## 11. 提交清理说明

`.gitignore` 已配置忽略以下内容：

- `node_modules/` 和 `frontend/node_modules/`；
- `dist/` 和 `frontend/dist/`；
- Python `__pycache__/` 和 `*.pyc`；
- `.env`、`.env.local`、`backend/.env`、`frontend/.env`；
- SQLite 数据库文件；
- 日志文件；
- `.vscode/`、`.idea/`、`*.iml`；
- `.DS_Store`、`Thumbs.db`。

如果发现日志或数据库文件已经被 Git 跟踪，应只取消跟踪，不删除本地文件，例如：

```powershell
git rm --cached --ignore-unmatch backend/uvicorn.out.log backend/uvicorn.err.log frontend/vite.out.log frontend/vite.err.log backend/data/algorithm_vision_app.db
```

## 12. 项目边界

- 本系统不是在线编译器；
- 不执行用户任意代码；
- 右侧源码区域只展示内置算法模板；
- AI 仅用于辅助解释当前算法步骤，不替代系统本身的算法逻辑；
- SQLite 适合课程设计和本地演示，不作为生产级高并发数据库；
- 项目没有实现复杂权限系统、多角色管理或线上部署流水线。
