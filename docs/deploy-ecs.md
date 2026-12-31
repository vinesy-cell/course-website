# 迁站手册：micangai.com 从 GitHub Pages 切到阿里云 ECS

适用对象：杭州下河迷仓文化创意有限公司 · MICANG AI 官网
服务器：ECS `i-bp168owd1cd4d9hjv2cd`（华东1 杭州，2核2G，3Mbps，Alibaba Cloud Linux 3.2104）
公网 IP：8.136.37.33

前置条件：**ICP 备案号已下发**。没下号之前不要执行第 3 步之后的任何一步，域名必须保持关闭。

## 0. 备案期红线（每次动服务器前先看这一节）

备案号没下来之前，服务器上**任何时刻都不许把站点目录挂出去**。判断标准只有一条：`curl -o /dev/null -w "%{http_code}" http://8.136.37.33/` 必须是 **403**；返回 200 就是在给备案添风险。

- Nginx `/etc/nginx/conf.d/micangai.conf` 的 root 必须是 `/var/www/micangai/closed`（空目录）
- 站点文件放在 `/var/www/micangai/current`，只做同步、不对外
- 服务器装了守护脚本 `/usr/local/bin/icp-guard.sh`，由 `/etc/cron.d/icp-guard` 每分钟跑一次：只要发现 root 被改回 `current`，立刻改回 `closed` 并 reload，日志在 `/var/log/icp-guard.log`
- 守护脚本靠标记文件 `/etc/micangai-icp-approved` 停止工作。**备案号正式下发、准备真正上线时，才创建这个文件**：`touch /etc/micangai-icp-approved`
- 备案期可以正常 rsync 站点文件、构建、改代码，但同步完不要 reload 成对外可访问状态；如需临时看效果，本地 `npm run dev`，不要占用公网 80
- 域名解析（www CNAME、@ A）在备案号下来前保持停用，只留企业邮箱那 8 条记录

## 0.1 上线前状态（当前）

- `micangai.com` 的 www CNAME 指向 `vinesy-cell.github.io`，已在老账号 maxlee008833 的云解析里**暂停**
- 企业邮箱相关 8 条记录（mail / smtp / imap / pop3 / @TXT / @MX×3）保持启用，不要动
- 站点源码在 `vinesy-cell/course-website`，main 分支，构建产物在 `dist/`
- 页脚备案号：`content/site-data.json` → `footer.icp` 留空时全站不出现；填入后 `npm run build` 自动注入所有页面并链接到 beian.miit.gov.cn

## 1. 拿到服务器 root 权限

两种方式，选一种：

**A. 控制台重置密码（会重启一次实例）**
ECS 控制台 → 实例 → 重置密码 → 设强密码 → 重启。之后用密码或 `ssh-copy-id` 换成密钥。

**B. 控制台云助手发命令（不重启）**
把本机公钥写进 `/root/.ssh/authorized_keys`：

```bash
mkdir -p /root/.ssh && chmod 700 /root/.ssh
echo "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIL0tOeNjXjH5jM7HaIgq5Y1bd/vmDZ0EWJ3ojMjLAsOn maxlee-course-site" >> /root/.ssh/authorized_keys
chmod 600 /root/.ssh/authorized_keys
```

本机验证：

```bash
ssh -i ~/.ssh/id_ed25519_course root@8.136.37.33 "hostname"
```

> 该实例当前 sshd 只开了 publickey，密码登录是关的，所以必须先走 A 或 B 才能进。

## 2. 装 Nginx

```bash
dnf install -y nginx
systemctl enable --now nginx
firewall-cmd --permanent --add-service=http --add-service=https && firewall-cmd --reload
```

阿里云安全组放行 80 / 443（入方向）。3Mbps 带宽够用，静态站不需要调优。

## 3. 部署站点

```bash
mkdir -p /var/www/micangai/releases
```

本机构建后同步（rsync 走 SSH）：

```bash
cd course-website
npm run build
rsync -avz --delete -e "ssh -i ~/.ssh/id_ed25519_course" dist/ root@8.136.37.33:/var/www/micangai/current/
```

Nginx 站点配置 `/etc/nginx/conf.d/micangai.conf`：

```nginx
server {
    listen 80;
    server_name micangai.com www.micangai.com;

    root /var/www/micangai/current;
    index index.html;

    location / {
        try_files $uri $uri/ $uri.html =404;
    }

    location ~* \.(css|js|png|jpg|jpeg|webp|svg|woff2)$ {
        expires 7d;
        add_header Cache-Control "public";
    }

    add_header X-Content-Type-Options nosniff;
    add_header X-Frame-Options SAMEORIGIN;
}

# 带尾斜杠的目录统一跳转，避免 /about 和 /about/ 两份内容
server {
    listen 80;
    server_name micangai.com www.micangai.com;
    location ~ ^/(.+[^/])$ {
        return 301 /$1/;
    }
}
```

```bash
nginx -t && systemctl reload nginx
```

先用 IP 验证能打开：`http://8.136.37.33/`（此时还没切域名，不影响备案状态）。

## 4. 切 DNS

老账号 maxlee008833 → 云解析 DNS → micangai.com → 解析设置：

1. 把 `www` 那条 CNAME 从「暂停」改为「启用」，记录值改成 `micangai.com`（或直接删掉，新建 CNAME 指向 `micangai.com`）
2. 新增 `@` 的 A 记录 → `8.136.37.33`
3. `www` 的 A 记录 → `8.136.37.33`（二选一，CNAME 和 A 不要同时存在）

TTL 设 600，等 10 分钟，`dig +short micangai.com` 应返回 8.136.37.33。

## 5. HTTPS

```bash
dnf install -y certbot python3-certbot-nginx
certbot --nginx -d micangai.com -d www.micangai.com --redirect --agree-tos -m 83907884@qq.com
systemctl enable --now certbot-renew.timer   # 自动续期
```

证书签发要求 80 端口可访问且域名已解析到本机，所以必须在第 4 步之后做。

## 6. 挂备案号

编辑 `content/site-data.json`：

```json
"footer": { "icp": "浙ICP备2026xxxxxx号-1" }
```

```bash
npm run build && npm run check
rsync -avz --delete -e "ssh -i ~/.ssh/id_ed25519_course" dist/ root@8.136.37.33:/var/www/micangai/current/
```

构建脚本会把备案号注入每个页面的 `</footer>` 前，链接指向 `https://beian.miit.gov.cn/`。首页必须能看到，这是管局核查项。

## 7. 收尾

- 公安联网备案：备案号下来后，用阿里云生成的**数据码**到全国互联网安全管理服务平台（beian.mps.gov.cn）提交，30 日内完成
- 确认 `https://www.micangai.com` 和 `https://micangai.com` 都能开，且自动跳 https
- 检查邮箱：给 83907884@qq.com 发一封测试信，确认企业邮箱没被 DNS 改动影响
- GitHub Pages 可以留着做备份，但 CNAME 文件要从 `public/` 里去掉，避免和国内站打架

## 回滚

出问题就把 DNS 改回暂停或指回 `vinesy-cell.github.io`，服务器上的东西不动。备案号一旦下来，网站必须能访问，否则会被取消备案，所以回滚窗口只有几分钟。

## 课件库密码门禁（2026-12-14 改版）

`/lectures/library/` 不再用 Nginx Basic Auth（浏览器原生弹窗要填用户名），改成一次性密码页 + cookie：

- 未持 `mc_lib` cookie 访问 `/lectures/library/**`，Nginx 直接 302 到 `/lectures/unlock.html?next=原路径`
- 密码页 `public/lectures/unlock.html` 用 PBKDF2 校验（密码不写入仓库，由负责人单独维护），通过后写 `mc_lib` cookie（30 天），再跳回原路径
- cookie 值必须与 `/etc/nginx/conf.d/micangai.conf` 里 `if ($cookie_mc_lib != "...")` 的字符串一致，改一边就要改另一边
- 这层是「挡住正常入口」，不替代服务器权限：cookie 值写在页面脚本里，懂行的人能伪造。真要放敏感材料，另起 Basic Auth 或加签名的后端鉴权
- 改完记得同步 `sync.sh` 的健康检查（现在期望 `302`，不是 `401`）

## 品牌片视频编码基准（2026-12-14）

- 服务器出口实测约 3.8–3.9 Mbps（3 Mbps 档），视频码率必须留余量，取 ≤2.0 Mbps。
- 现用两版：`micang-ai-15s-1080p30.mp4`（1920×1080@30，1877 kbps，3.5 MB）、`micang-ai-15s-720p30.mp4`（1280×720@30，941 kbps，1.9 MB），均 H.264 High + AAC 96k + `+faststart`。
- 页面 `src/film/index.html` 按 `data-hd`/`data-sd` 输出 src，≤640px 屏自动切 720p。
- nginx 对 mp4/webm/m4v/vtt 单独设 `expires 30d`，回访不再重复下载。
- 以后换片：先 `ffprobe` 看码率，超过 2.2 Mbps 就用上面的 ffmpeg 参数重编，别直接上传原片。
