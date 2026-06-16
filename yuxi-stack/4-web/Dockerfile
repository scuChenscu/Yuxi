# 开发阶段
FROM node:24-alpine AS development
WORKDIR /app
ENV TZ=Asia/Shanghai

RUN npm install -g pnpm@latest

COPY ./package*.json ./
COPY ./pnpm-lock.yaml* ./
RUN pnpm install --registry=https://registry.npmmirror.com

COPY . .

EXPOSE 5173
# 启动命令在 docker-compose.yml 中定义

# 生产阶段
FROM node:24-alpine AS build-stage
WORKDIR /app
RUN npm install -g pnpm@latest
COPY ./package*.json ./
COPY ./pnpm-lock.yaml* ./
RUN pnpm install --frozen-lockfile --registry=https://registry.npmmirror.com
COPY . .
RUN pnpm run build

# 生产环境运行
FROM nginx:alpine AS production
COPY --from=build-stage /app/dist /usr/share/nginx/html
COPY ./nginx/nginx.conf /etc/nginx/nginx.conf
COPY ./nginx/default.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
