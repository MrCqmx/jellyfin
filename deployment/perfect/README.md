# Perfect 影视库

此目录保存 Jellyfin 官方镜像的本机部署配置，未修改服务端核心代码。
运行版本固定为 10.11.11；源码来自 jellyfin/jellyfin，源码分支与镜像独立。

## 启动

在此目录执行：

```sh
cp .env.example .env
# 编辑 .env，填写媒体目录的绝对路径
docker compose up -d
python3 setup.py
```

浏览器打开 http://127.0.0.1:8097。仅监听本机回环地址，不开放公网或局域网端口。
宿主机的 8096 端口留给已有 Emby；Jellyfin 容器内部仍使用 8096。

`setup.py` 通过本机 API 创建管理员和媒体库并发起扫描，需要 Python 3。
账号为 `admin`，随机密码保存在 `data/admin.json`（权限 0600）。首次登录后可自行更改密码。
已配置且未改密码时可重复运行脚本，不会重复创建媒体库，只会再次请求扫描。
如果已改密码，脚本不会重置账号；请在网页中管理已有库。

媒体只读挂载到 `/media/perfect`。账号、数据库、海报缓存位于 `data/`，不纳入版本控制；`.env` 同样忽略。
禁止提交媒体清单、STRM 地址、密码和数据库。

## 媒体库设置

- 类型：电影；目录：`/media/perfect`。
- 优先读取已有 NFO 和本地海报，关闭所有在线元数据和图片抓取器。
- 禁用媒体旁写入、字幕下载、章节缩略图、Trickplay 和实时文件监控。
- 添加文件后可在管理控制台手动扫描；默认定时扫描仍可运行。
- STRM 只保存远端地址；播放依赖该地址可达及访问权限有效，不会复制完整影片。
- macOS 容器方案不是 Jellyfin 官方支持的平台，硬件转码不可用，扫描也需实测。
- 原媒体服务可能返回 500/404，入库不代表所有远端影片均可播放。
- 个别 NFO 的图片路径可能无效；Jellyfin 仍会尝试读取影片目录中的标准命名海报。

## 维护

```sh
docker compose ps
docker compose logs --tail 100
docker compose stop
docker compose start
```

备份前停止容器，然后备份 `.env` 和 `data/config`。`data/cache` 可重新生成。
更新镜像版本前先备份数据库；本地源码的修改不会自动进入官方镜像。

参考：https://jellyfin.org/docs/general/installation/container/
