FROM node:22-alpine AS builder
WORKDIR /workspace

COPY package.json /workspace/package.json
COPY packages/shared-types /workspace/packages/shared-types
COPY apps/widget /workspace/apps/widget

RUN npm install --workspace=@godase-ai/widget --include-workspace-root
ARG VITE_DEFAULT_API_URL=/api/v1
ENV VITE_DEFAULT_API_URL=$VITE_DEFAULT_API_URL
RUN npm --workspace=@godase-ai/widget run build

FROM nginx:1.27-alpine
COPY --from=builder /workspace/apps/widget/dist /usr/share/nginx/html/widget
COPY apps/demo /usr/share/nginx/html/demo
EXPOSE 80
