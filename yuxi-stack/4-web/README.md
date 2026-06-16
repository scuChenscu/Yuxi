# 4-web · Yuxi 前端

Vue 3 + Vite + Pinia SPA。

## 目录布局

```
4-web/
├── src/                ← Vue 源码（components/views/stores/apis/...）
├── public/
├── nginx/              ← 生产 nginx 配置（development 模式不使用）
│   ├── nginx.conf
│   └── default.conf
├── index.html
├── vite.config.js
├── package.json
├── pnpm-lock.yaml
├── eslint.config.js
├── Dockerfile          ← 多阶段：development / build-stage / production
├── docker-compose.yml
└── .env.example
```

## 启动 / 停止

```bash
cp .env.example .env
docker compose up -d
docker compose logs -f web
# 浏览器访问 http://localhost:5173

docker compose down
```

## 通信对端

| 对端 | 协议 | 默认地址 |
|---|---|---|
| 浏览器 | HTTP（vite dev server） | `:5173` |
| 浏览器 → 3-api（业务请求 + SSE） | HTTP/SSE | `${VITE_API_URL}` |

> **关键**：业务请求是**浏览器直接发给 api**，不经过 web 容器代理。所以 `VITE_API_URL` 必须填浏览器侧能访问到的地址。

## 学习要点

- **多阶段 Dockerfile**：
  - `development`：vite hot reload，挂载 src 实现热更新
  - `build-stage`：`pnpm run build` 产出静态资源
  - `production`：nginx 提供静态文件
- **`extra_hosts: host.docker.internal`**：让容器内的 vite dev server 也能反代到宿主机的 api
- **`apis/`** 模块约定：所有后端接口包装函数集中在 `src/apis/index.js`，组件通过 `import { xxxApi } from '@/apis'` 调用
- **Pinia stores**：`src/stores/agent.js` 等管理跨组件状态

## 生产构建（可选）

```bash
docker compose -f docker-compose.yml build --target production
# 或单独 build
docker build -t yuxi-web:prod --target production .
```
