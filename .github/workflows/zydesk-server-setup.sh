#!/usr/bin/env bash
# ZyDesk 服务器：安装脚本（升级服务 + 官网），第 5 版
#
# 用法（在服务器上）：  sudo bash zydesk-server-setup.sh
#
# 它做这些事：
#   1. 安装 nginx（一个很常用的网页服务程序；已经装过就跳过）
#   2. 升级服务：在 21120 端口上提供“只能下载”的升级文件（和第 1 版一样）
#   3. 官网：在 80 端口上提供官网首页和安装包下载
#   4. 安装两个命令：
#        zydesk-publish   发布新版本（已安装的软件收到更新，官网也跟着更新）
#        zydesk-site      重新生成官网首页（改了 /opt/zydesk/site.conf 之后用）
#
# 它不会动 hbbs / hbbr（远程连接用的那两个程序）和它们的数据。
# 重复运行是安全的：已经发布过的版本不会被删掉，/opt/zydesk/site.conf 里改过的设置也会保留。
# 以前运行过旧版的，直接再运行这一版就行。

set -euo pipefail

PORT=21120
SITE_PORT=80
ROOT=/opt/zydesk/update
SITE=/opt/zydesk/site
SITE_CONF=/etc/nginx/conf.d/zydesk-site.conf
SITE_HEADERS=/etc/nginx/snippets/zydesk-site-headers.conf

if [ "$(id -u)" != "0" ]; then
    echo "请在前面加 sudo 再运行：sudo bash zydesk-server-setup.sh"
    exit 1
fi

echo "[1/5] 安装 nginx ..."
FRESH_NGINX=0
if ! command -v nginx >/dev/null 2>&1; then
    FRESH_NGINX=1
    export DEBIAN_FRONTEND=noninteractive
    export NEEDRESTART_MODE=a       # 安装过程中不弹出“要重启哪些服务”的提问
    apt-get update -qq
    # 刚装好时 nginx 会试着占用 80 端口；即使这一步启动不成功也没关系，后面会换成我们自己的配置再启动
    apt-get install -y -qq nginx >/dev/null || true
    if ! command -v nginx >/dev/null 2>&1; then
        echo "失败：nginx 没有装上。请把上面的输出截图发出来。"
        exit 1
    fi
fi

echo "[2/5] 建立文件夹 $ROOT 和 $SITE ..."
mkdir -p "$ROOT/rustdesk/rustdesk/releases/download" "$ROOT/rustdesk/rustdesk/releases/tag" "$SITE"
echo "zydesk update server ok" > "$ROOT/ok.txt"
chmod -R a+rX /opt/zydesk

echo "[3/5] 写入升级服务的配置和两个命令 ..."
# 只有 nginx 是这次新装的，才去掉它自带的“欢迎页”（那个页面占用 80 端口，官网要用这个端口）
if [ "$FRESH_NGINX" = "1" ]; then
    rm -f /etc/nginx/sites-enabled/default
fi

cat > /etc/nginx/conf.d/zydesk-update.conf <<'NGINX_CONF'
# ZyDesk 升级文件服务：只读，只在 21120 端口
server {
    listen 21120 default_server;
    server_name _;
    root /opt/zydesk/update;

    autoindex off;          # 不允许列出文件夹里有什么
    server_tokens off;
    types { }               # 所有文件都按“下载”处理，下面单独指定的除外
    default_type application/octet-stream;
    add_header X-Content-Type-Options nosniff always;

    # 只允许读取，不允许上传、修改、删除
    if ($request_method !~ ^(GET|HEAD)$) {
        return 405;
    }

    location = /ok.txt {
        default_type text/plain;
    }
    # “最新版本是哪个”：不让中间环节缓存，发布后马上生效
    location = /rustdesk/rustdesk/releases/latest.json {
        default_type application/json;
        add_header Cache-Control "no-store" always;
        add_header X-Content-Type-Options nosniff always;
    }
    # 每个版本的下载页（自动升级失败时，软件里的“下载”按钮会打开它）
    location ^~ /rustdesk/rustdesk/releases/tag/ {
        default_type "text/html; charset=utf-8";
        add_header Cache-Control "no-store" always;
        add_header X-Content-Type-Options nosniff always;
    }
}
NGINX_CONF

cat > /usr/local/bin/zydesk-publish <<'PUBLISH_PY'
#!/usr/bin/env python3
"""zydesk-publish：把 GitHub 上下载的编译结果发布成新版本。

用法：先把下载到的压缩包（例如 server-update-1.0.14.zip）传到服务器上，然后运行
    sudo zydesk-publish
它会自己找到最新上传的那个压缩包（当前文件夹和登录用户的主文件夹都会找）。
也可以指定：sudo zydesk-publish 某个.zip
发布前会核对：版本号比已发布的大、安装包的大小和指纹与升级信息一致。有一项对不上就不发布。
发布成功后，已安装的软件会收到更新，官网上的版本号和下载按钮也会跟着更新。

另一个用法（安装脚本会自己调用，平时用不到）：
    sudo zydesk-publish --refresh-pages
把已发布各版本自己的下载页按现在的样子重新生成。安装包和升级信息一个字节都不动。
"""
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = os.environ.get("ZYDESK_UPDATE_ROOT", "/opt/zydesk/update")
REL = os.path.join(ROOT, "rustdesk", "rustdesk", "releases")
META, SIG, LATEST = "rustdesk-update.json", "rustdesk-update.json.sig", "latest.json"
VERSION_RE = r"[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,2}"
# 给官网用的三个文件（新版编译脚本才有；没有也照常发布）：名字 -> 最多多少字节
SITE_FILES = {"site.json": 4096, "LICENSE.txt": 200_000, "NOTICE.txt": 20_000}
SITE_CMD = os.environ.get("ZYDESK_SITE_CMD", "/usr/local/bin/zydesk-site")


def die(msg):
    print("没有发布。原因：" + msg)
    sys.exit(1)


def vkey(v):
    return tuple(int(x) for x in v.split("."))


class ZipSource:
    def __init__(self, path):
        self.path = path
        self.zf = zipfile.ZipFile(path)
        self.names = {}
        for n in self.zf.namelist():
            if n.endswith("/"):
                continue
            base = n.rsplit("/", 1)[-1]
            if base in self.names:
                die(f"压缩包里有两个同名文件：{base}")
            self.names[base] = n

    def has(self, name):
        return name in self.names

    def size(self, name):
        return self.zf.getinfo(self.names[name]).file_size

    def read(self, name):
        return self.zf.read(self.names[name])

    def copy_to(self, name, dst):
        h = hashlib.sha256()
        size = 0
        with self.zf.open(self.names[name]) as src, open(dst, "wb") as out:
            while True:
                chunk = src.read(1024 * 1024)
                if not chunk:
                    break
                h.update(chunk)
                size += len(chunk)
                out.write(chunk)
        return size, h.hexdigest()


class DirSource:
    def __init__(self, path):
        self.path = path

    def has(self, name):
        return os.path.isfile(os.path.join(self.path, name))

    def size(self, name):
        return os.path.getsize(os.path.join(self.path, name))

    def read(self, name):
        with open(os.path.join(self.path, name), "rb") as f:
            return f.read()

    def copy_to(self, name, dst):
        h = hashlib.sha256()
        size = 0
        with open(os.path.join(self.path, name), "rb") as src, open(dst, "wb") as out:
            while True:
                chunk = src.read(1024 * 1024)
                if not chunk:
                    break
                h.update(chunk)
                size += len(chunk)
                out.write(chunk)
        return size, h.hexdigest()


def find_source(args):
    if args:
        p = args[0]
        if os.path.isdir(p):
            return DirSource(p)
        if not os.path.isfile(p):
            die(f"找不到 {p}")
        try:
            return ZipSource(p)
        except zipfile.BadZipFile:
            die(f"{p} 不是一个完好的压缩包（可能没传完，重新传一次）")
    # 没有指定：在当前文件夹和几个常用的上传位置里，找最新的那个编译结果压缩包
    dirs = []
    for d in [os.getcwd(), os.path.expanduser("~" + os.environ.get("SUDO_USER", "")), os.path.expanduser("~"),
              "/home/lighthouse", "/home/ubuntu", "/root"]:
        d = os.path.realpath(d)
        if os.path.isdir(d) and d not in dirs:
            dirs.append(d)
    zips = []
    for d in dirs:
        try:
            names = os.listdir(d)
        except OSError:
            continue
        for f in names:
            p = os.path.join(d, f)
            if f.lower().endswith(".zip") and os.path.isfile(p):
                zips.append(p)
    zips.sort(key=os.path.getmtime, reverse=True)
    for z in zips:
        try:
            src = ZipSource(z)
        except (zipfile.BadZipFile, OSError):
            continue
        if src.has(META):
            print(f"使用压缩包：{z}")
            return src
    if os.path.isfile(META):
        return DirSource(".")
    die("没有找到编译结果的压缩包（找过这些文件夹：" + "、".join(dirs) + "）。请先把从 GitHub 下载的那个 zip 传到服务器上，"
        "再运行一次（如果压缩包里没有 rustdesk-update.json，说明那次编译没有配置签名钥匙或没有填服务器地址）")


def current_version():
    try:
        with open(os.path.join(REL, LATEST), encoding="utf-8") as f:
            url = json.load(f)["url"]
        v = url.rstrip("/").rsplit("/", 1)[-1]
        return v if re.fullmatch(VERSION_RE, v) else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def site_files(src, version):
    """官网要用的那几个文件里，这一包带了哪些、内容对不对。不对的那个不要，其余照常。"""
    good = {}
    for name, limit in SITE_FILES.items():
        if not src.has(name):
            continue
        if src.size(name) > limit:
            print(f"注意：{name} 比预期的大得多，没有采用（不影响发布）")
            continue
        data = src.read(name)
        if name == "site.json":
            try:
                doc = json.loads(data.decode("utf-8"))
                ok = isinstance(doc, dict) and doc.get("version") == version
            except ValueError:
                ok = False
        elif name == "LICENSE.txt":
            ok = b"GNU AFFERO GENERAL PUBLIC LICENSE" in data[:2000]
        else:
            try:
                data.decode("utf-8")
                ok = True
            except ValueError:
                ok = False
        if ok:
            good[name] = data
        else:
            print(f"注意：{name} 的内容和预期的不一样，没有采用（不影响发布）")
    return good


def tag_page(app, version, file_name, size):
    """这个版本的下载页：软件里更新失败时，“下载”按钮打开的就是它。"""
    e = html.escape
    mb = size / (1024 * 1024)
    return (
        "<!doctype html>\n<html lang=\"zh-CN\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{e(app)} {e(version)}</title>\n"
        "<style>\n"
        "body { margin: 0; background: #fff; color: #17302D; font: 17px/1.8 \"PingFang SC\", \"Microsoft YaHei UI\", \"Microsoft YaHei\", \"Noto Sans CJK SC\", sans-serif; }\n"
        ".box { max-width: 720px; margin: 0 auto; padding: 0 28px; }\n"
        ".top { background: #087A72; color: #fff; padding: 44px 0; }\n"
        ".top h1 { margin: 0; font-size: 32px; line-height: 1.3; }\n"
        ".main { padding: 40px 0; }\n"
        ".btn { display: inline-block; background: #087A72; color: #fff; text-decoration: none; font-size: 19px; font-weight: 600; line-height: 1; padding: 18px 30px; border-radius: 10px; }\n"
        ".btn:hover { background: #06514C; }\n"
        "p { margin: 22px 0 0; }\n"
        ".small { color: #4E625E; font-size: 15px; overflow-wrap: anywhere; }\n"
        "</style>\n</head>\n<body>\n"
        f"<div class=\"top\"><div class=\"box\"><h1>{e(app)} {e(version)}</h1></div></div>\n"
        "<div class=\"main\"><div class=\"box\">\n"
        f"<a class=\"btn\" href=\"../download/{e(version)}/{e(file_name)}\">下载安装包</a>\n"
        "<p>下载完成后运行安装包，按照安装向导完成安装，即可升级至该版本。原有设置将自动保留。</p>\n"
        f"<p class=\"small\">文件名称：{e(file_name)}<br>文件大小：{mb:.1f} MB</p>\n"
        "</div></div>\n</body>\n</html>\n"
    )


def app_name(file_name, version):
    return file_name.split(f"-{version}-")[0] if f"-{version}-" in file_name else "ZyDesk"


def refresh_pages():
    """已发布各版本自己的下载页，按现在的样子重新生成。只改 tag/ 下面的网页，别的文件都不碰。
    某个版本的升级信息读不懂、或者安装包不在了，就跳过它（它原来的页面留着）。返回重新生成了几个。"""
    tag_dir = os.path.join(REL, "tag")
    done = 0
    if not os.path.isdir(tag_dir):
        return done
    for version in sorted(os.listdir(tag_dir)):
        page = os.path.join(tag_dir, version)
        folder = os.path.join(REL, "download", version)
        if not re.fullmatch(VERSION_RE, version) or os.path.islink(page) or not os.path.isfile(page):
            continue
        try:
            with open(os.path.join(folder, META), "rb") as f:
                meta = json.loads(f.read(1_000_000).decode("utf-8"))
            art = meta["artifacts"][0]
            file_name, size = art["file_name"], art["size"]
        except (OSError, ValueError, KeyError, IndexError, TypeError):
            continue
        if (meta.get("version") != version or not isinstance(file_name, str) or not re.fullmatch(r"[A-Za-z0-9._-]+\.exe", file_name)
                or isinstance(size, bool) or not isinstance(size, int) or size <= 0):
            continue
        exe = os.path.join(folder, file_name)
        if os.path.islink(exe) or not os.path.isfile(exe):
            continue
        text = tag_page(app_name(file_name, version), version, file_name, size).encode("utf-8")
        try:
            with open(page, "rb") as f:
                if f.read() == text:
                    continue
            fd, tmp = tempfile.mkstemp(prefix=".page-", dir=tag_dir)
            try:
                with os.fdopen(fd, "wb") as f:
                    f.write(text)
                os.chmod(tmp, 0o644)
                os.replace(tmp, page)
            except BaseException:
                if os.path.lexists(tmp):
                    os.unlink(tmp)
                raise
        except OSError:
            continue
        done += 1
    return done


def main():
    argv = sys.argv[1:]
    force = "--force" in argv
    args = [a for a in argv if not a.startswith("-")]
    if not os.path.isdir(REL):
        die(f"找不到 {REL}，请先运行一次安装脚本：sudo bash zydesk-server-setup.sh")
    if not os.access(REL, os.W_OK):
        die("没有写入权限。请在命令前面加 sudo：sudo zydesk-publish")
    if "--refresh-pages" in argv:
        count = refresh_pages()
        if count:
            print(f"已发布版本的下载页已按新的样式更新（{count} 个）。")
        return

    src = find_source(args)
    for name in (META, SIG, LATEST):
        if not src.has(name):
            die(f"编译结果里缺少 {name}")

    try:
        meta = json.loads(src.read(META).decode("utf-8"))
        sig = json.loads(src.read(SIG).decode("utf-8"))
        latest = json.loads(src.read(LATEST).decode("utf-8"))
        version = meta["version"]
        artifacts = meta["artifacts"]
        art = artifacts[0]
        file_name, url, size, sha256 = art["file_name"], art["url"], art["size"], art["sha256"]
        latest_url = latest["url"]
        sig["signature"]
    except (ValueError, KeyError, IndexError, TypeError):
        die("升级文件的内容读不懂（文件可能损坏了，重新下载、重新传一次）")

    if not isinstance(version, str) or not re.fullmatch(VERSION_RE, version):
        die(f"版本号的写法不对：{version}")
    if len(artifacts) != 1 or not isinstance(file_name, str) or not re.fullmatch(r"[A-Za-z0-9._-]+\.exe", file_name):
        die("升级信息里的安装包描述不对")
    if not isinstance(url, str) or not url.endswith(f"/rustdesk/rustdesk/releases/download/{version}/{file_name}"):
        die("升级信息里的下载地址和版本号、文件名对不上")
    if not isinstance(latest_url, str) or not latest_url.endswith(f"/rustdesk/rustdesk/releases/tag/{version}"):
        die("latest.json 和升级信息里的版本号对不上")
    if not src.has(file_name):
        die(f"编译结果里缺少安装包 {file_name}")
    extras = site_files(src, version)
    app = app_name(file_name, version)

    old = current_version()
    dest = os.path.join(REL, "download", version)
    if old and vkey(version) <= vkey(old) and not force:
        die(f"现在已发布的是 {old}，这次的是 {version}。新版本的版本号必须更大，否则已安装的软件不会升级")
    if os.path.isdir(dest) and not force:
        die(f"{version} 这个版本已经发布过了")

    tmp = tempfile.mkdtemp(prefix=".publish-", dir=REL)
    try:
        got_size, got_sha = src.copy_to(file_name, os.path.join(tmp, file_name))
        if got_size != size or got_sha != str(sha256).lower():
            die("安装包的大小或指纹和升级信息里写的不一样（压缩包可能没传完，重新传一次）")
        with open(os.path.join(tmp, META), "wb") as f:
            f.write(src.read(META))
        with open(os.path.join(tmp, SIG), "wb") as f:
            f.write(src.read(SIG))
        for name, data in extras.items():
            with open(os.path.join(tmp, name), "wb") as f:
                f.write(data)
        with open(os.path.join(tmp, "tagpage"), "w", encoding="utf-8") as f:
            f.write(tag_page(app, version, file_name, size))
        with open(os.path.join(tmp, LATEST), "wb") as f:
            f.write(src.read(LATEST))

        for name in os.listdir(tmp):
            os.chmod(os.path.join(tmp, name), 0o644)
        os.makedirs(dest, exist_ok=True)
        os.chmod(dest, 0o755)
        # 先放安装包和升级信息，最后才换 latest.json：软件看到“有新版本”时，文件一定已经都在了
        for name in (file_name, META, SIG, *extras):
            os.replace(os.path.join(tmp, name), os.path.join(dest, name))
        # 重新发布同一个版本（--force）时，上一次留下、这一次没有的官网文件不再留着
        for name in SITE_FILES:
            if name not in extras and os.path.lexists(os.path.join(dest, name)):
                os.unlink(os.path.join(dest, name))
        os.makedirs(os.path.join(REL, "tag"), exist_ok=True)
        os.replace(os.path.join(tmp, "tagpage"), os.path.join(REL, "tag", version))
        os.replace(os.path.join(tmp, LATEST), os.path.join(REL, LATEST))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print(f"已发布：版本 {version}" + (f"（之前是 {old}）" if old else "（这是第一个版本）"))
    print(f"  安装包：{file_name}，{size} 字节")
    print("  已经装了旧版本的电脑，下次打开软件时会提示升级。")
    # 官网上的版本号和下载按钮跟着更新。这一步不成功也不影响上面已经完成的发布
    if os.path.isfile(SITE_CMD):
        try:
            done = subprocess.run([sys.executable, SITE_CMD, "--quiet"], capture_output=True, text=True, timeout=300)
            failed = done.returncode != 0
            detail = (done.stdout + done.stderr).strip()
        except (OSError, subprocess.SubprocessError) as err:
            failed, detail = True, str(err)
        if failed:
            print("  注意：官网没有更新成功。请运行一次 sudo zydesk-site ，把它显示的内容发出来。")
            if detail:
                print("  " + detail.replace("\n", "\n  "))
        else:
            if detail:
                print("  " + detail.replace("\n", "\n  "))
            print("  官网上的版本号和下载按钮也已更新。")


if __name__ == "__main__":
    main()
PUBLISH_PY
chmod 755 /usr/local/bin/zydesk-publish

cat > /usr/local/bin/zydesk-site <<'SITE_PY'
#!/usr/bin/env python3
"""zydesk-site：生成（或更新）官网首页。

用法：  sudo zydesk-site
它读取已经发布的最新版本（由 zydesk-publish 发布的那一个）和 /opt/zydesk/site.conf 里的设置，
写出 /opt/zydesk/site 里的网页，并把首页上的“下载”按钮指到最新的安装包。
每次运行 zydesk-publish 之后它会自动运行一次；改了 site.conf 之后请手动运行一次。
"""
import datetime
import hashlib
import html
import json
import os
import re
import shutil
import sys
import tempfile

UPDATE_ROOT = os.environ.get("ZYDESK_UPDATE_ROOT", "/opt/zydesk/update")
SITE_ROOT = os.environ.get("ZYDESK_SITE_ROOT", "/opt/zydesk/site")
CONF = os.environ.get("ZYDESK_SITE_CONF", "/opt/zydesk/site.conf")
REL = os.path.join(UPDATE_ROOT, "rustdesk", "rustdesk", "releases")
META, LATEST, SITE_JSON = "rustdesk-update.json", "latest.json", "site.json"
VERSION_RE = r"[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,2}"
NAME_RE = r"[A-Za-z][A-Za-z0-9_-]{1,29}"
URL_RE = r"https?://[A-Za-z0-9]([A-Za-z0-9.-]{0,251}[A-Za-z0-9])?(:[0-9]{1,5})?(/[A-Za-z0-9._~/-]{0,200})?"
# 安装包里没有带源代码地址、site.conf 里也没有填时，用这个地址
DEFAULT_SOURCE_URL = "https://github.com/lei326/rustdesk"
UPSTREAM_URL = "https://github.com/rustdesk/rustdesk"
GENERATOR = "zydesk-site 4"

CONF_TEMPLATE = """\
# ZyDesk 官网的设置。改完以后运行一次：sudo zydesk-site
# 每行一项，写法是  名字 = 内容 。以 # 开头的行是说明，不起作用。

# 软件名字。留空 = 用安装包自带的名字
name =

# 首页大标题下面的一句话介绍。留空 = 用默认的那一句
intro =

# 浏览器标签页上的标题（搜索引擎、收藏夹里显示的也是它），最多 80 个字。
# 留空 = 用默认的：软件名字 远程桌面软件官网 - 远程控制、文件传输、无人值守
title =

# 源代码地址（开源许可证要求在提供下载的页面上给出）。
# 留空 = 用安装包自带的地址；想换成国内更容易打开的镜像地址，就填在这里
source_url =

# 页脚“版权所有”后面的名字，例如公司名或您的名字。留空 = 用软件名字
owner =

# 备案号，例如 粤ICP备12345678号。还没有备案就留空
icp =

# 联系邮箱。不想公开就留空
email =

# 常见问题里要不要有“Windows 提示未知发布者”这一条：yes / no
# 安装包还没有代码签名证书时建议保留；买了证书、给安装包签名以后改成 no
unsigned_faq = yes

# 安装包的下载地址。留空 = 直接从这台服务器下载（一般留空就行）。
# 如果把安装包另外传到了对象存储或 CDN（下载更快，也不占这台服务器的带宽），把那个地址填在这里，
# 例如 https://example.com/ZyDesk_Setup.exe 。注意：每次发布新版本后，要把新的安装包也传到那个地址
download_url =
"""
CONF_KEYS = ("name", "intro", "title", "source_url", "owner", "icp", "email", "unsigned_faq", "download_url")


def warn(msg):
    print("注意：" + msg)


def die(msg):
    print("官网没有更新。原因：" + msg)
    sys.exit(1)


def read_conf():
    """site.conf 里的设置。读不懂的行会提示出来，但不会让整个命令失败。"""
    conf = {k: "" for k in CONF_KEYS}
    conf["unsigned_faq"] = "yes"
    try:
        with open(CONF, encoding="utf-8-sig") as f:
            lines = f.read().splitlines()
    except OSError:
        return conf
    for n, line in enumerate(lines, 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, sep, value = line.partition("=")
        key, value = key.strip(), value.strip()
        if not sep or key not in CONF_KEYS:
            warn(f"{CONF} 第 {n} 行看不懂，已忽略：{line[:60]}")
            continue
        if len(value) > 300 or any(ord(c) < 32 for c in value):
            warn(f"{CONF} 第 {n} 行的内容太长或者有不能用的字符，已忽略")
            continue
        conf[key] = value
    if conf["name"] and not re.fullmatch(NAME_RE, conf["name"]):
        warn("site.conf 里的 name 写法不对（英文字母开头，只能有字母、数字、- 和 _），已改用安装包自带的名字")
        conf["name"] = ""
    if len(conf["title"]) > 80:
        warn("site.conf 里的 title 超过 80 个字，已改用默认的标题")
        conf["title"] = ""
    if conf["source_url"] and not re.fullmatch(URL_RE, conf["source_url"]):
        warn("site.conf 里的 source_url 写法不对（应当以 http:// 或 https:// 开头），已改用安装包自带的地址")
        conf["source_url"] = ""
    if conf["email"] and not re.fullmatch(r"[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9.-]{1,190}\.[A-Za-z]{2,24}", conf["email"]):
        warn("site.conf 里的 email 写法不对，页面上不显示邮箱")
        conf["email"] = ""
    if conf["download_url"] and not (re.fullmatch(URL_RE, conf["download_url"]) and conf["download_url"].lower().endswith(".exe")):
        warn("site.conf 里的 download_url 写法不对（应当以 http:// 或 https:// 开头、以 .exe 结尾），下载按钮仍然指向这台服务器")
        conf["download_url"] = ""
    if conf["unsigned_faq"].lower() not in ("yes", "no"):
        warn("site.conf 里的 unsigned_faq 只能是 yes 或 no，已按 yes 处理")
        conf["unsigned_faq"] = "yes"
    conf["unsigned_faq"] = conf["unsigned_faq"].lower()
    return conf


def latest_release():
    """已经发布的最新版本：它的版本号、安装包、大小、指纹、发布时间。没有发布过就返回 None。"""
    try:
        with open(os.path.join(REL, LATEST), encoding="utf-8") as f:
            url = json.load(f)["url"]
        version = url.rstrip("/").rsplit("/", 1)[-1]
        if not re.fullmatch(VERSION_RE, version):
            return None
        folder = os.path.join(REL, "download", version)
        with open(os.path.join(folder, META), encoding="utf-8") as f:
            meta = json.load(f)
        art = meta["artifacts"][0]
        file_name, size, sha256 = art["file_name"], art["size"], str(art["sha256"]).lower()
        published = str(meta.get("published_at") or "")
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        return None
    if meta.get("version") != version or not isinstance(file_name, str) or not re.fullmatch(r"[A-Za-z0-9._-]+\.exe", file_name):
        return None
    if not isinstance(size, int) or size <= 0 or not re.fullmatch(r"[0-9a-f]{64}", sha256):
        return None
    exe = os.path.join(folder, file_name)
    try:
        if os.path.getsize(exe) != size:
            return None
    except OSError:
        return None
    rel = {"version": version, "folder": folder, "file_name": file_name, "exe": exe, "size": size, "sha256": sha256,
           "published": published, "site": {}}
    # 安装包自带的说明（新版编译脚本才有）：每一项都单独核对，不合格的就当作没有
    try:
        with open(os.path.join(folder, SITE_JSON), encoding="utf-8") as f:
            site = json.load(f)
        if isinstance(site, dict) and site.get("version") == version:
            checks = {"app": NAME_RE, "setup_name": r"[A-Za-z][A-Za-z0-9_-]{1,40}\.exe", "source_url": URL_RE,
                      "source_commit": r"[0-9a-f]{40}", "base": r"RustDesk [0-9][0-9A-Za-z.-]{0,20}"}
            for key, pattern in checks.items():
                value = site.get(key)
                if isinstance(value, str) and re.fullmatch(pattern, value):
                    rel["site"][key] = value
    except (OSError, ValueError):
        pass
    return rel


def human_size(n):
    mb = n / (1024 * 1024)
    return f"{mb:.1f} MB" if mb >= 1 else f"{max(1, round(n / 1024))} KB"


def beijing_date(published):
    """发布时间（世界协调时）换成北京时间的日期。读不出来就返回空。"""
    try:
        t = datetime.datetime.strptime(published, "%Y-%m-%dT%H:%M:%SZ") + datetime.timedelta(hours=8)
    except ValueError:
        return ""
    return f"{t.year} 年 {t.month} 月 {t.day} 日"


LOGO = (
    '<svg viewBox="0 0 100 100" width="{size}" height="{size}" aria-hidden="true" focusable="false">'
    '<defs><linearGradient id="zy-g{n}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#26D0AC"/>'
    '<stop offset="1" stop-color="#08808A"/></linearGradient></defs>'
    '<rect x="4.5" y="4.5" width="91" height="91" rx="22.5" fill="url(#zy-g{n})"/>'
    '<path d="M30 31.5H70L30 68.5H70" fill="none" stroke="#fff" stroke-width="10.8" stroke-linecap="round" stroke-linejoin="round"/>'
    '<circle cx="30" cy="31.5" r="9.2" fill="#fff"/><circle cx="70" cy="68.5" r="9.2" fill="#fff"/></svg>'
)
LOGO_REVERSED = (
    '<svg viewBox="0 0 100 100" width="{size}" height="{size}" aria-hidden="true" focusable="false">'
    '<rect x="4.5" y="4.5" width="91" height="91" rx="22.5" fill="#fff"/>'
    '<path d="M30 31.5H70L30 68.5H70" fill="none" stroke="#087A72" stroke-width="10.8" stroke-linecap="round" stroke-linejoin="round"/>'
    '<circle cx="30" cy="31.5" r="9.2" fill="#087A72"/><circle cx="70" cy="68.5" r="9.2" fill="#087A72"/></svg>'
)
FAVICON = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
    '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#26D0AC"/>'
    '<stop offset="1" stop-color="#08808A"/></linearGradient></defs>'
    '<rect x="4.5" y="4.5" width="91" height="91" rx="22.5" fill="url(#g)"/>'
    '<path d="M30 31.5H70L30 68.5H70" fill="none" stroke="#fff" stroke-width="10.8" stroke-linecap="round" stroke-linejoin="round"/>'
    '<circle cx="30" cy="31.5" r="9.2" fill="#fff"/><circle cx="70" cy="68.5" r="9.2" fill="#fff"/></svg>\n'
)

# 首页大图：两块屏幕显示同一个桌面，两个鼠标指针一起移动、一起点击（纯绘图，不加载任何外部文件）。
# 桌面画面要画两遍（两块屏幕各一遍），所以里面不用 id。
ART_SCENE = """<rect width="220" height="132" fill="url(#zy-wall)"/>
          <circle cx="186" cy="14" r="62" fill="#fff" fill-opacity=".05"/>
          <circle cx="22" cy="130" r="46" fill="#fff" fill-opacity=".04"/>
          <g fill="#fff" fill-opacity=".55">
            <rect x="12" y="14" width="13" height="13" rx="3.5"/><rect x="12" y="40" width="13" height="13" rx="3.5"/><rect x="12" y="66" width="13" height="13" rx="3.5"/>
          </g>
          <g fill="#fff" fill-opacity=".3">
            <rect x="10" y="30" width="17" height="2.4" rx="1.2"/><rect x="10" y="56" width="17" height="2.4" rx="1.2"/><rect x="10" y="82" width="17" height="2.4" rx="1.2"/>
          </g>
          <rect x="49" y="19" width="130" height="88" rx="6" fill="#032E2B" fill-opacity=".35"/>
          <rect x="46" y="15" width="130" height="88" rx="6" fill="#fff"/>
          <path d="M46 21a6 6 0 0 1 6-6h118a6 6 0 0 1 6 6v8H46z" fill="#E8F3F1"/>
          <rect x="54" y="20" width="34" height="4" rx="2" fill="#17302D" fill-opacity=".55"/>
          <g fill="#9DB5B0"><circle cx="154" cy="22" r="1.7"/><circle cx="161" cy="22" r="1.7"/><circle cx="168" cy="22" r="1.7"/></g>
          <path d="M46 29h34v74H52a6 6 0 0 1-6-6z" fill="#F3F8F7"/>
          <g fill="#17302D" fill-opacity=".22">
            <rect x="53" y="38" width="20" height="3.4" rx="1.7"/><rect x="53" y="48" width="16" height="3.4" rx="1.7"/><rect x="53" y="58" width="20" height="3.4" rx="1.7"/><rect x="53" y="68" width="13" height="3.4" rx="1.7"/>
          </g>
          <rect x="88" y="37" width="40" height="4.6" rx="2.3" fill="#17302D" fill-opacity=".78"/>
          <rect x="88" y="48" width="80" height="13" rx="3.5" fill="#EEF5F3"/>
          <rect class="zy-row" x="88" y="64" width="80" height="13" rx="3.5" fill="#FFD98A"/>
          <rect x="88" y="80" width="80" height="13" rx="3.5" fill="#EEF5F3"/>
          <g fill="#087A72"><rect x="92" y="51.5" width="6" height="6" rx="1.6"/><rect x="92" y="67.5" width="6" height="6" rx="1.6"/><rect x="92" y="83.5" width="6" height="6" rx="1.6"/></g>
          <g fill="#17302D" fill-opacity=".45"><rect x="103" y="53" width="38" height="3" rx="1.5"/><rect x="103" y="69" width="46" height="3" rx="1.5"/><rect x="103" y="85" width="30" height="3" rx="1.5"/></g>
          <rect y="119" width="220" height="13" fill="#032E2B" fill-opacity=".8"/>
          <rect x="7" y="122.5" width="6.5" height="6.5" rx="1.8" fill="#26D0AC"/>
          <g fill="#fff" fill-opacity=".5"><rect x="22" y="123" width="5.5" height="5.5" rx="1.4"/><rect x="33" y="123" width="5.5" height="5.5" rx="1.4"/><rect x="44" y="123" width="5.5" height="5.5" rx="1.4"/></g>
          <g fill="#fff" fill-opacity=".45"><rect x="192" y="123" width="20" height="2.2" rx="1.1"/><rect x="198" y="127" width="14" height="2.2" rx="1.1"/></g>
          <circle class="zy-rip" cx="146" cy="70" r="11" fill="none" stroke="#FFC24A" stroke-width="2.4" opacity=".6"/>
          <g class="zy-cur" transform="translate(146 70)"><path class="zy-tip" d="M0 0V16.4L4.3 12.5 7.2 18.9 9.9 17.7 7.1 11.4H12.8Z" fill="#FFC24A" stroke="#17302D" stroke-width="1.3" stroke-linejoin="round"/></g>"""
ART = """      <svg class="art" viewBox="0 0 600 456" role="img" aria-label="示意图：在主控端输入设备代码建立连接后，被控端的桌面与鼠标操作同步显示在主控端">
        <defs>
          <linearGradient id="zy-wall" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0C6F68"/><stop offset="1" stop-color="#053F3B"/></linearGradient>
          <clipPath id="zy-clip-a"><rect width="220" height="132" rx="4"/></clipPath>
          <clipPath id="zy-clip-b"><path d="M0 0h220v128a4 4 0 0 1-4 4H4a4 4 0 0 1-4-4z"/></clipPath>
        </defs>
        <rect x="310" y="36" width="276" height="188" rx="13" fill="#033B37" fill-opacity=".38"/>
        <rect x="300" y="24" width="276" height="188" rx="13" fill="#fff"/>
        <g transform="translate(309 33) scale(1.1727)" clip-path="url(#zy-clip-a)">
          %(scene)s
        </g>
        <circle cx="438" cy="200" r="3" fill="#C9DEDA"/>
        <path d="M428 212h20l3 20h-26z" fill="#D5E6E3"/>
        <rect x="390" y="230" width="96" height="11" rx="5.5" fill="#fff"/>
        <rect x="34" y="182" width="330" height="222" rx="14" fill="#033B37" fill-opacity=".38"/>
        <rect x="24" y="170" width="330" height="222" rx="14" fill="#fff"/>
        <rect x="34" y="180" width="310" height="202" rx="6" fill="#D9ECE8"/>
        <rect x="59" y="194" width="266" height="184" rx="8" fill="#06514C" fill-opacity=".22"/>
        <rect x="56" y="190" width="266" height="184" rx="8" fill="#fff"/>
        <rect x="65" y="197" width="13" height="13" rx="3.6" fill="#12A594"/>
        <path d="M69 200.6h5.2l-5.2 5.8h5.2" fill="none" stroke="#fff" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
        <rect x="85" y="201" width="52" height="5" rx="2.5" fill="#17302D" fill-opacity=".7"/>
        <circle cx="150" cy="203.5" r="3.2" fill="#FFC24A"/>
        <rect x="158" y="201.5" width="26" height="4" rx="2" fill="#17302D" fill-opacity=".3"/>
        <g fill="none" stroke="#9DB5B0" stroke-width="1.5" stroke-linecap="round"><path d="M277 204h8"/><rect x="291.5" y="199.5" width="8" height="8" rx="1.5"/><path d="M306 199.5l8 8M314 199.5l-8 8"/></g>
        <g transform="translate(61 216) scale(1.1636)" clip-path="url(#zy-clip-b)">
          %(scene)s
        </g>
        <rect x="2" y="392" width="374" height="14" rx="7" fill="#F4FBFA"/>
        <rect x="158" y="392" width="62" height="5" rx="2.5" fill="#C4DAD6"/>
        <path class="zy-link" d="M440 268V243" fill="none" stroke="#FFC24A" stroke-width="3" stroke-linecap="round" stroke-dasharray="1 8"/>
        <rect x="340" y="276" width="220" height="104" rx="17" fill="#033B37" fill-opacity=".38"/>
        <rect x="332" y="266" width="220" height="104" rx="17" fill="#fff"/>
        <text x="354" y="301" fill="#4E625E" font-size="18">设备代码</text>
        <circle cx="470" cy="294.5" r="5" fill="#FFC24A"/>
        <circle class="zy-halo" cx="470" cy="294.5" r="5" fill="none" stroke="#FFC24A" stroke-width="2" opacity="0"/>
        <text x="483" y="301" fill="#087A72" font-size="18">已连接</text>
        <text class="num" x="354" y="346" fill="#17302D" font-size="34" font-weight="600" textLength="176" lengthAdjust="spacingAndGlyphs">328 416 907</text>
        <rect x="188" y="38" width="96" height="38" rx="19" fill="#fff" fill-opacity=".16"/>
        <text x="236" y="64.5" fill="#fff" font-size="21" text-anchor="middle">被控端</text>
        <rect x="141" y="414" width="96" height="38" rx="19" fill="#fff" fill-opacity=".16"/>
        <text x="189" y="440.5" fill="#fff" font-size="21" text-anchor="middle">主控端</text>
      </svg>""" % {"scene": ART_SCENE}


PAGE = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="generator" content="{{generator}}">
<title>{{title}}</title>
<meta name="description" content="{{intro}}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<style>
:root {
  --teal: #087A72;
  --teal-deep: #06514C;
  --mist: #E8F3F1;
  --paper: #FFFFFF;
  --line: #D6E2DF;
  --ink: #17302D;
  --ink-2: #4E625E;
  --amber: #8A5200;
  --amber-bg: #FFF6E3;
  --font: "PingFang SC", "HarmonyOS Sans SC", "MiSans", "Microsoft YaHei UI", "Microsoft YaHei",
          "Noto Sans CJK SC", "Source Han Sans SC", "Segoe UI", sans-serif;
  --num: "Bahnschrift", "DIN Alternate", "Roboto Condensed", "Segoe UI", "Helvetica Neue", Arial, sans-serif;
}
* { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; scroll-behavior: smooth; }
body {
  margin: 0;
  background: var(--paper);
  color: var(--ink);
  font: 400 17px/1.8 var(--font);
  -webkit-font-smoothing: antialiased;
}
a { color: var(--teal); text-underline-offset: 3px; }
a:hover { color: var(--teal-deep); }
:focus-visible { outline: 3px solid #F2B84B; outline-offset: 3px; border-radius: 4px; }
h1, h2, h3, p, dl, dd, ol, ul { margin: 0; }
h1, h2, h3, summary { text-wrap: balance; }
p { text-wrap: pretty; }
ol, ul { padding: 0; list-style: none; }
.wrap { max-width: 1080px; margin: 0 auto; padding: 0 28px; }
.num { font-family: var(--num); font-variant-numeric: tabular-nums; }
.skip { position: absolute; left: -999px; top: 8px; background: #fff; color: var(--teal-deep); padding: 8px 14px; border-radius: 6px; z-index: 2; }
.skip:focus { left: 12px; }

/* ---- 顶部：青绿色的一整块 */
.hero { background: var(--teal); color: #fff; }
.bar { display: flex; align-items: center; justify-content: space-between; height: 76px; }
.brand { display: flex; align-items: center; gap: 12px; color: #fff; text-decoration: none; font: 600 23px/1 var(--num); letter-spacing: .01em; }
.brand:hover { color: #fff; }
.menu { display: flex; align-items: center; gap: 34px; font-size: 16px; }
.menu a { color: #fff; text-decoration: none; opacity: .9; }
.menu a:hover { opacity: 1; text-decoration: underline; }
.menu .menu-cta { opacity: 1; border: 1.5px solid rgba(255, 255, 255, .75); border-radius: 8px; padding: 5px 18px; }
.menu .menu-cta:hover { background: #fff; color: var(--teal-deep); text-decoration: none; }
.hero-grid { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 40px; align-items: center; padding: 56px 0 96px; }
.hero h1 { font-size: clamp(32px, 4.9vw, 58px); line-height: 1.24; font-weight: 700; letter-spacing: .01em; }
.lead { margin-top: 24px; max-width: 26em; font-size: 19px; line-height: 1.8; color: rgba(255, 255, 255, .92); }
.cta { margin-top: 40px; }
.btn { display: inline-flex; align-items: center; gap: 12px; background: #fff; color: var(--teal-deep); text-decoration: none;
       font-size: 19px; font-weight: 600; line-height: 1; padding: 19px 30px; border-radius: 10px; }
.btn:hover { background: var(--mist); color: var(--teal-deep); }
.btn svg { flex: none; }
.btn-off { display: inline-block; border: 1.5px dashed rgba(255, 255, 255, .6); border-radius: 10px; padding: 16px 26px; font-size: 17px; }
.facts { display: flex; flex-wrap: wrap; gap: 14px 36px; margin-top: 30px; }
.facts dt { font-size: 14px; color: rgba(255, 255, 255, .78); line-height: 1.4; }
.facts dd { font-size: 19px; line-height: 1.5; }
.art { width: 100%; height: auto; display: block; }
.art text { font-family: var(--font); }
.art .num { font-family: var(--num); }
.zy-cur { animation: zy-move 5.6s ease-in-out infinite; }
.zy-tip { transform-box: fill-box; transform-origin: 0 0; animation: zy-press 5.6s ease-in-out infinite; }
.zy-rip { transform-box: fill-box; transform-origin: center; animation: zy-rip 5.6s ease-out infinite; }
.zy-row { animation: zy-row 5.6s linear infinite; }
.zy-link { animation: zy-flow 1.2s linear infinite; }
.zy-halo { transform-box: fill-box; transform-origin: center; animation: zy-halo 2.4s ease-out infinite; }
@keyframes zy-move { 0%, 10% { transform: translate(198px, 104px); } 38%, 80% { transform: translate(146px, 70px); } 100% { transform: translate(198px, 104px); } }
@keyframes zy-press { 0%, 41% { transform: scale(1); } 45% { transform: scale(.8); } 50%, 100% { transform: scale(1); } }
@keyframes zy-rip { 0%, 44% { opacity: 0; transform: scale(.3); } 48% { opacity: .9; } 68%, 100% { opacity: 0; transform: scale(1.8); } }
@keyframes zy-row { 0%, 45% { fill: #EEF5F3; } 49%, 88% { fill: #FFD98A; } 96%, 100% { fill: #EEF5F3; } }
@keyframes zy-flow { to { stroke-dashoffset: -9; } }
@keyframes zy-halo { 0% { opacity: .8; transform: scale(1); } 80%, 100% { opacity: 0; transform: scale(2.6); } }

/* ---- 正文各段 */
.sec { padding: 92px 0; }
.sec h2 { font-size: 34px; line-height: 1.3; font-weight: 700; letter-spacing: .01em; }
.sec-next { padding-top: 0; }
.band { background: var(--mist); }
.cases { margin-top: 44px; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 44px; }
.cases li { border-top: 3px solid var(--teal); padding-top: 22px; }
.cases h3 { font-size: 20px; line-height: 1.5; font-weight: 600; }
.cases p { margin-top: 10px; color: var(--ink-2); }
.sec-intro { margin-top: 14px; max-width: 34em; color: var(--ink-2); }

.feat { margin-top: 44px; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); column-gap: 64px; }
.feat li { display: grid; grid-template-columns: 30px minmax(0, 1fr); gap: 4px 20px; align-items: start; align-content: start; padding: 28px 0 30px; border-top: 1px solid var(--line); }
.feat svg { margin-top: 2px; color: var(--teal); grid-row: 1 / span 2; }
.feat h3 { font-size: 20px; line-height: 1.6; font-weight: 600; }
.feat p { color: var(--ink-2); }

.steps { margin-top: 52px; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 44px; counter-reset: step; }
.steps li { position: relative; padding-top: 74px; counter-increment: step; }
.steps li::before { content: counter(step); position: absolute; left: 0; top: 0; width: 52px; height: 52px; border-radius: 50%;
                    background: var(--teal); color: #fff; font: 600 26px/52px var(--num); text-align: center; }
.steps li::after { content: ""; position: absolute; left: 68px; right: -28px; top: 26px; border-top: 2px solid var(--line); }
.steps li:last-child::after { display: none; }
.steps h3 { font-size: 20px; line-height: 1.5; font-weight: 600; }
.steps p { margin-top: 10px; color: var(--ink-2); }

.warn { margin-top: 72px; background: var(--amber-bg); border-left: 5px solid #E0A030; border-radius: 0 12px 12px 0; padding: 26px 30px; }
.warn h3 { font-size: 19px; line-height: 1.5; font-weight: 600; color: var(--amber); }
.warn p { margin-top: 8px; max-width: 40em; color: #4A3A1C; }

.faq { margin-top: 36px; border-bottom: 1px solid var(--line); }
.faq details { border-top: 1px solid var(--line); }
.faq summary { cursor: pointer; list-style: none; position: relative; padding: 22px 48px 22px 0; font-size: 19px; font-weight: 600; line-height: 1.6; }
.faq summary::-webkit-details-marker { display: none; }
.faq summary:focus-visible { outline-offset: -3px; }
.faq summary::after { content: ""; position: absolute; right: 8px; top: 50%; width: 11px; height: 11px; margin-top: -9px;
                      border-right: 2px solid var(--teal); border-bottom: 2px solid var(--teal); transform: rotate(45deg); }
.faq details[open] summary::after { transform: rotate(-135deg); margin-top: -3px; }
.faq details p { padding: 0 48px 24px 0; max-width: 40em; color: var(--ink-2); }

.get { background: var(--mist); }
.get-grid { display: grid; grid-template-columns: minmax(0, 4fr) minmax(0, 6fr); gap: 48px; align-items: start; }
.get .btn { margin-top: 30px; background: var(--teal); color: #fff; }
.get .btn:hover { background: var(--teal-deep); color: #fff; }
.get .btn-off { border-color: var(--teal); color: var(--teal-deep); margin-top: 30px; }
.file { border-top: 1px solid #C2D6D2; }
.file div { display: grid; grid-template-columns: 7.5em minmax(0, 1fr); gap: 16px; padding: 14px 0; border-bottom: 1px solid #C2D6D2; }
.file dt { color: var(--ink-2); }
.file dd { overflow-wrap: anywhere; }

.foot { padding: 36px 0 44px; font-size: 15px; line-height: 1.9; color: var(--ink-2); }
.foot .wrap { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px 40px; }
.foot-top { display: flex; align-items: center; gap: 10px; color: var(--ink); font: 600 19px/1 var(--num); }
.foot-legal { display: flex; flex-wrap: wrap; gap: 4px 26px; }
.foot-legal a { color: var(--ink-2); }
.foot-legal a:hover { color: var(--teal-deep); }

@media (max-width: 860px) {
  body { font-size: 16px; }
  .hero-grid { grid-template-columns: minmax(0, 1fr); gap: 44px; padding: 36px 0 60px; }
  .lead { font-size: 17px; }
  .sec { padding: 64px 0; }
  .sec h2 { font-size: 28px; }
  .feat { grid-template-columns: minmax(0, 1fr); }
  .cases { grid-template-columns: minmax(0, 1fr); gap: 30px; margin-top: 32px; }
  .steps { grid-template-columns: minmax(0, 1fr); gap: 36px; }
  .steps li { padding: 0 0 0 72px; min-height: 52px; }
  .steps li::after { display: none; }
  .get-grid { grid-template-columns: minmax(0, 1fr); gap: 36px; }
  .warn { margin-top: 56px; padding: 22px 22px; }
}
@media (max-width: 560px) {
  .wrap { padding: 0 20px; }
  .menu { gap: 18px; }
  .menu .menu-more { display: none; }
  .btn { width: 100%; justify-content: center; }
  .file div { grid-template-columns: minmax(0, 1fr); gap: 2px; }
}
@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  .zy-cur, .zy-tip, .zy-rip, .zy-row, .zy-link, .zy-halo { animation: none; }
}
</style>
</head>
<body>
<a class="skip" href="#main">跳至主要内容</a>

<header class="hero">
  <div class="wrap">
    <nav class="bar" aria-label="页面导航">
      <a class="brand" href="/">{{logo_big}}<span>{{name}}</span></a>
      <div class="menu">
        <a class="menu-more" href="#features">产品功能</a>
        <a class="menu-more" href="#cases">应用场景</a>
        <a class="menu-more" href="#faq">常见问题</a>
        <a class="menu-cta" href="#download">下载</a>
      </div>
    </nav>
    <div class="hero-grid">
      <div>
        <h1>随时随地，<br>远程控制您的电脑</h1>
        <p class="lead">{{intro}}</p>
        <div class="cta">{{hero_button}}</div>
{{hero_facts}}
      </div>
{{art}}
    </div>
  </div>
</header>

<main id="main">
  <section class="sec" id="features">
    <div class="wrap">
      <h2>产品功能</h2>
      <p class="sec-intro">覆盖远程控制、文件传输与设备管理等常用需求。</p>
      <ul class="feat">
        <li>
          <svg width="30" height="30" viewBox="0 0 30 30" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="24" height="16" rx="2.5"/><path d="M10 26h10M15 21v5"/><path d="M13 9.5v8l2.3-2 1.6 3.4 1.6-.8-1.6-3.3 3-.2z" fill="currentColor" stroke="none"/></svg>
          <h3>远程控制</h3>
          <p>通过设备代码和密码验证建立连接，实时查看远程设备的桌面，并使用键盘和鼠标进行操作。</p>
        </li>
        <li>
          <svg width="30" height="30" viewBox="0 0 30 30" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9h17M16 4l5 5-5 5"/><path d="M26 21H9M14 16l-5 5 5 5"/></svg>
          <h3>文件传输</h3>
          <p>支持在主控端与被控端之间双向传输文件和文件夹，无需借助第三方工具。</p>
        </li>
        <li>
          <svg width="30" height="30" viewBox="0 0 30 30" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="15" cy="15" r="11"/><path d="M15 8.5V15l4.5 3"/></svg>
          <h3>无人值守</h3>
          <p>为设备设置安全密码后，软件随系统启动并在后台保持待命，无需现场人员配合即可随时接入。</p>
        </li>
        <li>
          <svg width="30" height="30" viewBox="0 0 30 30" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 8h15M11 15h15M11 22h15"/><circle cx="5" cy="8" r="1.4" fill="currentColor"/><circle cx="5" cy="15" r="1.4" fill="currentColor"/><circle cx="5" cy="22" r="1.4" fill="currentColor"/></svg>
          <h3>设备列表</h3>
          <p>自动保存已连接的设备，支持为设备自定义名称，便于识别和快速连接。</p>
        </li>
        <li>
          <svg width="30" height="30" viewBox="0 0 30 30" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="6" cy="8" r="3"/><circle cx="24" cy="22" r="3"/><path d="M9 8h12L9 22h12"/></svg>
          <h3>跨网络连接</h3>
          <p>无需公网 IP，无需配置路由器，不同网络下的设备均可互联。系统优先建立点对点直连，直连不可用时自动切换为中继转发。</p>
        </li>
        <li>
          <svg width="30" height="30" viewBox="0 0 30 30" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6" y="13" width="18" height="13" rx="2.5"/><path d="M10 13V9.5a5 5 0 0 1 10 0V13"/><path d="M15 18v3.5"/></svg>
          <h3>安全可控</h3>
          <p>会话数据全程加密传输。被控端实时显示连接方信息，并可随时中断连接。</p>
        </li>
      </ul>
    </div>
  </section>

  <section class="sec band" id="cases">
    <div class="wrap">
      <h2>应用场景</h2>
      <ul class="cases">
        <li>
          <h3>远程办公</h3>
          <p>在家中或出差途中访问办公室电脑，随时调取资料、处理工作。</p>
        </li>
        <li>
          <h3>远程协助</h3>
          <p>为同事、客户或家人提供远程技术支持，直接操作对方设备，快速定位并解决问题。</p>
        </li>
        <li>
          <h3>设备运维</h3>
          <p>远程访问无人值守的设备，完成日常巡检、软件维护与故障排查。</p>
        </li>
      </ul>
    </div>
  </section>

  <section class="sec" id="howto">
    <div class="wrap">
      <h2>快速上手</h2>
      <p class="sec-intro">三步即可建立远程连接。</p>
      <ol class="steps">
        <li>
          <h3>安装软件</h3>
          <p>在主控端（发起控制的设备）和被控端（接受控制的设备）上分别下载并安装 {{name}}。</p>
        </li>
        <li>
          <h3>获取设备代码</h3>
          <p>在被控端打开 {{name}}，主界面将显示设备代码和临时密码。</p>
        </li>
        <li>
          <h3>发起连接</h3>
          <p>在主控端输入被控端的设备代码并点击“连接”，通过密码验证后即可开始远程控制。</p>
        </li>
      </ol>
      <div class="warn" role="note">
        <h3>安全提示</h3>
        <p>设备代码和密码是访问您设备的凭证，请仅提供给您信任的人。如有人以“客服”“退款”“公检法”等名义，要求您安装远程控制软件并提供设备代码和密码，请提高警惕并予以拒绝，谨防电信网络诈骗。</p>
      </div>
    </div>
  </section>

  <section class="sec sec-next" id="faq">
    <div class="wrap">
      <h2>常见问题</h2>
      <div class="faq">
        <details>
          <summary>{{name}} 支持哪些操作系统？</summary>
          <p>目前提供 Windows 版本，支持 64 位 Windows 10 和 Windows 11。</p>
        </details>
        <details>
          <summary>不同网络下的设备可以互相连接吗？</summary>
          <p>可以。主控端与被控端均接入互联网即可建立连接，无需公网 IP，也无需进行端口映射等网络配置。</p>
        </details>
        <details>
          <summary>临时密码与安全密码有什么区别？</summary>
          <p>临时密码由软件自动生成，可随时刷新，适用于临时的远程协助。安全密码由用户自行设置，长期有效，适用于在无人值守的情况下访问自己的设备。</p>
        </details>
        <details>
          <summary>如何暂停或关闭远程访问？</summary>
          <p>在主界面关闭“允许远程本设备”开关，即可暂停接受远程连接，需要时可重新开启。如需完全退出，请右键单击系统托盘中的 {{name}} 图标，然后选择“退出”。</p>
        </details>
        <details>
          <summary>如何更新到最新版本？</summary>
          <p>软件启动时会自动检测新版本并提示更新。您也可以在“设置”的“关于”页面中点击“检查更新”。</p>
        </details>
        <details>
          <summary>如何卸载 {{name}}？</summary>
          <p>打开 Windows“设置”中的“应用”，在已安装的应用列表中找到 {{name}} 并选择“卸载”。您也可以通过开始菜单 {{name}} 文件夹中的“卸载 {{name}}”完成卸载。</p>
        </details>
{{faq_unsigned}}
      </div>
    </div>
  </section>

  <section class="sec get" id="download">
    <div class="wrap get-grid">
      <div>
        <h2>下载 {{name}}</h2>
        <p class="sec-intro">{{get_intro}}</p>
        {{get_button}}
      </div>
{{file_table}}
    </div>
  </section>
</main>

<footer class="foot">
  <div class="wrap">
    <div class="foot-top">{{logo_small}}<span>{{name}}</span></div>
    <div class="foot-legal">
{{legal}}
    </div>
  </div>
</footer>
</body>
</html>
"""
NOTICE_PAGE_NAME = "open-source.html"
# “开源软件声明”单独一页。首页最下面一行有链接指到这里。
NOTICE_PAGE = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="generator" content="{{generator}}">
<title>开源软件声明 - {{name}}</title>
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<style>
:root {
  --teal: #087A72;
  --teal-deep: #06514C;
  --line: #D6E2DF;
  --ink: #17302D;
  --ink-2: #4E625E;
  --font: "PingFang SC", "HarmonyOS Sans SC", "MiSans", "Microsoft YaHei UI", "Microsoft YaHei",
          "Noto Sans CJK SC", "Source Han Sans SC", "Segoe UI", sans-serif;
  --num: "Bahnschrift", "DIN Alternate", "Roboto Condensed", "Segoe UI", "Helvetica Neue", Arial, sans-serif;
}
* { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body { margin: 0; background: #fff; color: var(--ink); font: 400 17px/1.8 var(--font); -webkit-font-smoothing: antialiased; }
a { color: var(--teal); text-underline-offset: 3px; }
a:hover { color: var(--teal-deep); }
:focus-visible { outline: 3px solid #F2B84B; outline-offset: 3px; border-radius: 4px; }
h1, p, dl, dd { margin: 0; }
.wrap { max-width: 800px; margin: 0 auto; padding: 0 28px; }
.top { background: var(--teal); }
.top .wrap { display: flex; align-items: center; height: 76px; }
.brand { display: flex; align-items: center; gap: 12px; color: #fff; text-decoration: none; font: 600 23px/1 var(--num); letter-spacing: .01em; }
.brand:hover { color: #fff; }
main { padding: 64px 0 72px; }
h1 { font-size: 34px; line-height: 1.3; font-weight: 700; letter-spacing: .01em; }
main p { margin-top: 20px; max-width: 40em; text-wrap: pretty; }
.list { margin-top: 36px; border-top: 1px solid var(--line); }
.list div { display: grid; grid-template-columns: 7.5em minmax(0, 1fr); gap: 16px; padding: 14px 0; border-bottom: 1px solid var(--line); }
.list dt { color: var(--ink-2); }
.list dd { overflow-wrap: anywhere; }
.back { display: inline-block; margin-top: 40px; }
.foot { border-top: 1px solid var(--line); padding: 26px 0 40px; font-size: 15px; color: var(--ink-2); }
@media (max-width: 560px) {
  body { font-size: 16px; }
  .wrap { padding: 0 20px; }
  main { padding: 44px 0 56px; }
  h1 { font-size: 28px; }
  .list div { grid-template-columns: minmax(0, 1fr); gap: 2px; }
}
</style>
</head>
<body>
<header class="top">
  <div class="wrap"><a class="brand" href="/">{{logo_big}}<span>{{name}}</span></a></div>
</header>
<main>
  <div class="wrap">
    <h1>开源软件声明</h1>
    <p>{{name}} 基于开源软件 RustDesk 修改开发，依据 GNU Affero 通用公共许可证第 3 版（GNU AGPL-3.0）发布。您可以依据该许可证的条款使用、修改和分发本软件。</p>
    <p>本软件按“现状”提供，在适用法律允许的范围内不附带任何担保，具体内容以许可证全文为准。</p>
    <dl class="list">
{{rows}}
    </dl>
    <a class="back" href="/">返回首页</a>
  </div>
</main>
<footer class="foot">
  <div class="wrap">{{legal}}</div>
</footer>
</body>
</html>
"""


DOWNLOAD_ICON = ('<svg width="22" height="22" viewBox="0 0 22 22" fill="none" stroke="currentColor" stroke-width="2.2" '
                 'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 3v11M6 10l5 5 5-5M4 19h14"/></svg>')
ICP_SITE = "https://beian.miit.gov.cn/"


def fill(template, values):
    def one(match):
        key = match.group(1)
        if key not in values:
            raise KeyError(key)
        return values[key]
    out = re.sub(r"\{\{([a-z_]+)\}\}", one, template)
    return out


def build_page(conf, rel):
    e = html.escape
    site = rel["site"] if rel else {}
    name = conf["name"] or site.get("app") or ""
    if not name and rel:
        m = re.fullmatch(r"(%s)-%s-[A-Za-z0-9_]+\.exe" % (NAME_RE, VERSION_RE), rel["file_name"])
        name = m.group(1) if m else ""
    name = name or "ZyDesk"
    setup_name = site.get("setup_name") or f"{name}_Setup.exe"
    intro = conf["intro"] or (f"{name} 是一款远程桌面软件，提供远程控制、文件传输与无人值守访问等功能，"
                              "适用于远程办公、远程协助与设备运维等场景。连接全程加密，跨网络即连即用。")
    source_url = conf["source_url"] or site.get("source_url") or DEFAULT_SOURCE_URL
    # 安装包自带了“这一版对应的源代码”时，链接直接指到那一版（地址和版本标记必须是同一份说明里一起给出的）；
    # site.conf 里另填了地址就按填的来
    exact_url = source_url
    if (not conf["source_url"] and site.get("source_url") and site.get("source_commit")
            and site["source_url"].startswith("https://github.com/")):
        exact_url = f"{site['source_url']}/tree/{site['source_commit']}"

    values = {
        "generator": e(GENERATOR),
        "name": e(name),
        "intro": e(intro),
        "title": e(conf["title"] or f"{name} 远程桌面软件官网 - 远程控制、文件传输、无人值守"),
        "logo_big": LOGO_REVERSED.format(size=40),
        "logo_small": LOGO.format(size=26, n=2),
        "art": ART,
    }
    if rel:
        # 默认从这台服务器下载；site.conf 里另填了下载地址（对象存储、CDN）就用那个地址
        if conf["download_url"]:
            link = f'href="{e(conf["download_url"])}" rel="noopener"'
        else:
            link = f'href="/download/{e(setup_name)}" download'
        date = beijing_date(rel["published"])
        values["hero_button"] = f'<a class="btn" {link}>{DOWNLOAD_ICON}立即下载</a>'
        facts = [("当前版本", f'<span class="num">{e(rel["version"])}</span>'), ("安装包大小", f'<span class="num">{e(human_size(rel["size"]))}</span>')]
        if date:
            facts.append(("发布日期", e(date)))
        facts.append(("系统要求", "Windows 10 / 11（64 位）"))
        values["hero_facts"] = ('        <dl class="facts">\n' + "".join(
            f"          <div><dt>{k}</dt><dd>{v}</dd></div>\n" for k, v in facts) + "        </dl>")
        values["get_intro"] = "安装包为单个可执行文件，下载后运行并按照安装向导完成安装。软件支持在线更新，新版本发布后将自动提示。"
        values["get_button"] = f'<a class="btn" {link}>{DOWNLOAD_ICON}立即下载</a>'
        rows = [("文件名称", e(setup_name)), ("版本号", f'<span class="num">{e(rel["version"])}</span>')]
        if date:
            rows.append(("发布日期", e(date)))
        rows += [("文件大小", f'<span class="num">{e(human_size(rel["size"]))}</span>'),
                 ("系统要求", "Windows 10、Windows 11（64 位）")]
        values["file_table"] = ('      <div>\n        <dl class="file">\n' + "".join(
            f"          <div><dt>{k}</dt><dd>{v}</dd></div>\n" for k, v in rows)
            + "        </dl>\n      </div>")
    else:
        values["hero_button"] = '<span class="btn-off">安装包即将发布，敬请期待</span>'
        values["hero_facts"] = ""
        values["get_intro"] = "安装包即将发布，敬请期待。"
        values["get_button"] = ""
        values["file_table"] = "      <div></div>"

    if conf["unsigned_faq"] == "yes" and rel:
        values["faq_unsigned"] = (
            "        <details>\n"
            "          <summary>安装时系统提示“未知发布者”，应如何处理？</summary>\n"
            "          <p>当前安装包尚未完成代码签名，Windows 可能显示“未知发布者”或“Windows 已保护你的电脑”的提示。"
            "请确认安装包下载自本站后，点击“更多信息”并选择“仍要运行”，即可继续安装。</p>\n"
            "        </details>")
    else:
        values["faq_unsigned"] = ""

    has_licence = bool(rel) and os.path.isfile(os.path.join(rel["folder"], "LICENSE.txt"))
    has_notice = bool(rel) and os.path.isfile(os.path.join(rel["folder"], "NOTICE.txt"))
    year = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=8)).year
    owner = f"      <span>© {year} {e(conf['owner'] or name)}</span>"
    # 首页最下面一行：开源软件声明、源代码这两个链接要和下载按钮在同一页上
    # （许可证要求：提供下载的地方要写明源代码在哪里），完整的声明放在单独的一页
    legal = [owner,
             f'      <a href="/{NOTICE_PAGE_NAME}">开源软件声明</a>',
             f'      <a href="{e(exact_url)}" rel="noopener">源代码</a>']
    if conf["icp"]:
        legal.append(f'      <a href="{ICP_SITE}" rel="noopener">{e(conf["icp"])}</a>')
    if conf["email"]:
        legal.append(f'      <span>联系邮箱：<a href="mailto:{e(conf["email"])}">{e(conf["email"])}</a></span>')
    values["legal"] = "\n".join(legal)

    # “开源软件声明”那一页
    rows = [("源代码", f'<a href="{e(exact_url)}" rel="noopener">'
                       + ("本版本对应的源代码" if exact_url != source_url else "源代码仓库") + "</a>")]
    if has_licence:
        rows.append(("许可证", '<a href="/LICENSE.txt">GNU AGPL-3.0 许可证全文</a>'))
    else:
        rows.append(("许可证", '<a href="https://www.gnu.org/licenses/agpl-3.0.html" rel="noopener">GNU AGPL-3.0 许可证全文</a>'))
    if has_notice:
        rows.append(("声明文件", '<a href="/NOTICE.txt">NOTICE.txt</a>'))
    rows.append(("原始项目", f'<a href="{UPSTREAM_URL}" rel="noopener">RustDesk</a>'))
    notice = fill(NOTICE_PAGE, {
        "generator": e(GENERATOR),
        "name": e(name),
        "logo_big": LOGO_REVERSED.format(size=40),
        "rows": "".join(f"    <div><dt>{k}</dt><dd>{v}</dd></div>\n" for k, v in rows).rstrip("\n"),
        "legal": owner.strip(),
    })
    return fill(PAGE, values), notice, name, setup_name, has_licence, has_notice


def write_atomic(path, data):
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", dir=os.path.dirname(path))
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def place_installer(rel, setup_name):
    """让 /download/安装包名 指向最新的安装包：同一个文件的另一个名字（不占双份空间），不行就复制一份。"""
    folder = os.path.join(SITE_ROOT, "download")
    os.makedirs(folder, exist_ok=True)
    os.chmod(folder, 0o755)
    target = os.path.join(folder, setup_name)
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", dir=folder)
    os.close(fd)
    os.unlink(tmp)
    try:
        try:
            os.link(rel["exe"], tmp)
        except OSError:
            shutil.copyfile(rel["exe"], tmp)
        os.chmod(tmp, 0o644)
        # 复制出来的那一份也核对一遍，免得把半个文件放到下载按钮后面
        h = hashlib.sha256()
        with open(tmp, "rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        if h.hexdigest() != rel["sha256"]:
            die("已发布的安装包和它的指纹对不上（文件可能损坏了）。请重新发布一次：sudo zydesk-publish --force 压缩包")
        os.replace(tmp, target)
    finally:
        if os.path.lexists(tmp):
            os.unlink(tmp)
    # 以前的安装包名字（比如软件改过名）不再留着
    for other in os.listdir(folder):
        if other != setup_name:
            p = os.path.join(folder, other)
            if os.path.isfile(p) or os.path.islink(p):
                os.unlink(p)


def main():
    quiet = "--quiet" in sys.argv[1:]
    if not os.path.isdir(REL):
        die(f"找不到 {REL}，请先运行一次安装脚本：sudo bash zydesk-server-setup.sh")
    try:
        os.makedirs(SITE_ROOT, exist_ok=True)
        probe = tempfile.NamedTemporaryFile(dir=SITE_ROOT)
        probe.close()
    except OSError:
        die("没有写入权限。请在命令前面加 sudo：sudo zydesk-site")
    os.chmod(SITE_ROOT, 0o755)
    # 设置文件还没有的话，写一份带说明的（已经有的不动）
    if not os.path.lexists(CONF):
        try:
            with open(CONF, "w", encoding="utf-8") as f:
                f.write(CONF_TEMPLATE)
            os.chmod(CONF, 0o644)
        except OSError:
            warn(f"没能写出设置文件 {CONF}，这次先用默认设置")

    conf = read_conf()
    rel = latest_release()
    page, notice, name, setup_name, has_licence, has_notice = build_page(conf, rel)

    if rel:
        place_installer(rel, setup_name)
    else:
        shutil.rmtree(os.path.join(SITE_ROOT, "download"), ignore_errors=True)
    for text, present in (("LICENSE.txt", has_licence), ("NOTICE.txt", has_notice)):
        dst = os.path.join(SITE_ROOT, text)
        if present:
            with open(os.path.join(rel["folder"], text), "rb") as f:
                write_atomic(dst, f.read())
        elif os.path.lexists(dst):
            os.unlink(dst)
    write_atomic(os.path.join(SITE_ROOT, "favicon.svg"), FAVICON.encode("utf-8"))
    write_atomic(os.path.join(SITE_ROOT, NOTICE_PAGE_NAME), notice.encode("utf-8"))
    # 首页最后才换：它出现的时候，下载按钮指向的文件一定已经在了
    write_atomic(os.path.join(SITE_ROOT, "index.html"), page.encode("utf-8"))

    if not quiet:
        if rel:
            where = conf["download_url"] or f"/download/{setup_name}"
            print(f"官网已更新：{name} {rel['version']}，下载按钮指向 {where}（{human_size(rel['size'])}）")
        else:
            print("官网已生成，但还没有发布过任何版本，所以页面上暂时没有下载按钮。发布一个版本（sudo zydesk-publish）之后会自动补上。")


if __name__ == "__main__":
    main()
SITE_PY
chmod 755 /usr/local/bin/zydesk-site

# 已发布各版本自己的下载页（软件里更新没成功时，“下载”按钮打开的那一页）按现在的样式重新生成。
# 只改那几个网页；安装包和升级信息一个字节都不动
/usr/local/bin/zydesk-publish --refresh-pages || true

echo "[4/5] 官网 ..."
# 先把网页生成出来（已经发布过版本的话，下载按钮马上就能用）。
# 官网的设置文件 /opt/zydesk/site.conf 还没有的话，这一步会写一份带说明的；已经有的不动
/usr/local/bin/zydesk-site || echo "注意：官网首页这次没有重新生成（原因见上面一行）。"

# 80 端口能不能给官网用？被别的网站或别的程序占着的话，官网先不启用，升级服务照常
SITE_ON=1
SITE_WHY=""
DEFAULT_LINK=/etc/nginx/sites-enabled/default
if [ -e "$DEFAULT_LINK" ] || [ -L "$DEFAULT_LINK" ]; then
    # nginx 自带的“欢迎页”如果原封未动，就停用它（只是取消启用，文件还在 sites-available 里）
    STOCK_SUM="$(dpkg-query -W -f='${Conffiles}\n' nginx-common 2>/dev/null | awk '$1 == "/etc/nginx/sites-available/default" {print $2}' || true)"
    NOW_SUM="$(md5sum "$DEFAULT_LINK" 2>/dev/null | awk '{print $1}' || true)"
    if [ -n "$STOCK_SUM" ] && [ "$STOCK_SUM" = "$NOW_SUM" ]; then
        rm -f "$DEFAULT_LINK"
        echo "      已停用 nginx 自带的欢迎页（它占用 80 端口）。"
    fi
fi
OTHERS="$(grep -lE '^[[:space:]]*listen[[:space:]]+([^;#]*:)?80([[:space:]]|;)' /etc/nginx/sites-enabled/* /etc/nginx/conf.d/*.conf 2>/dev/null | grep -vxF "$SITE_CONF" || true)"
LISTENING=""
if command -v ss >/dev/null 2>&1; then
    LISTENING="$(ss -H -ltnp "sport = :$SITE_PORT" 2>/dev/null || true)"
fi
if [ -n "$OTHERS" ]; then
    SITE_ON=0
    SITE_WHY="80 端口已经被这台服务器上别的网站配置占用：$(echo "$OTHERS" | tr '\n' ' ')"
elif [ -n "$LISTENING" ] && [ "${LISTENING#*nginx}" = "$LISTENING" ]; then
    SITE_ON=0
    SITE_WHY="80 端口正被别的程序占用（不是 nginx）"
fi

write_site_conf() {
    mkdir -p /etc/nginx/snippets
    cat > "$SITE_HEADERS" <<'NGINX_HEADERS'
# ZyDesk 官网每个回应都带的安全设置
add_header X-Content-Type-Options "nosniff" always;
add_header X-Frame-Options "DENY" always;
add_header Referrer-Policy "no-referrer" always;
add_header Content-Security-Policy "default-src 'none'; style-src 'unsafe-inline'; img-src 'self' data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'" always;
NGINX_HEADERS
    cat > "$SITE_CONF" <<'NGINX_SITE'
# ZyDesk 官网：只读的静态网页，80 端口
server {
    listen 80;
    server_name _;
    root /opt/zydesk/site;
    index index.html;

    charset utf-8;
    autoindex off;          # 不允许列出文件夹里有什么
    server_tokens off;
    gzip_types text/plain image/svg+xml;
    include snippets/zydesk-site-headers.conf;

    # 只允许读取，不允许上传、修改、删除
    if ($request_method !~ ^(GET|HEAD)$) {
        return 405;
    }

    # 首页：浏览器每次都先问一下“有没有更新”，发布新版本后马上看得到
    location = / {
        try_files /index.html =404;
        add_header Cache-Control "no-cache" always;
        include snippets/zydesk-site-headers.conf;
    }
    location = /index.html {
        add_header Cache-Control "no-cache" always;
        include snippets/zydesk-site-headers.conf;
    }
    # 安装包：一律按“下载文件”处理
    location /download/ {
        types { }
        default_type application/octet-stream;
        add_header Content-Disposition "attachment" always;
        add_header Cache-Control "no-cache" always;
        include snippets/zydesk-site-headers.conf;
    }
    location = /favicon.ico {
        return 204;
    }
    # 以点开头的文件（生成网页时的临时文件）不给看
    location ~ /\. {
        return 404;
    }
    location / {
        try_files $uri =404;
    }
}
NGINX_SITE
}

remove_site_conf() {
    rm -f "$SITE_CONF" "$SITE_HEADERS"
}

# 先不带官网检查一遍：这时候通不过，问题出在这台服务器上别的 nginx 配置里，和官网无关
remove_site_conf
if ! nginx -t >/dev/null 2>&1; then
    echo
    echo "失败：nginx 的配置检查没有通过，原因在下面（不是这个脚本写的配置造成的）："
    nginx -t || true
    echo "请把上面这几行截图发出来。"
    exit 1
fi
if [ "$SITE_ON" = "1" ]; then
    write_site_conf
    if ! nginx -t >/dev/null 2>&1; then
        remove_site_conf
        SITE_ON=0
        SITE_WHY="官网的配置没有通过 nginx 的检查"
    fi
fi

echo "[5/5] 启动并自检 ..."
nginx -t
systemctl enable nginx >/dev/null 2>&1 || true
if ! systemctl restart nginx; then
    if [ "$SITE_ON" = "1" ]; then
        # 多半是 80 端口被占用：先保证升级服务能用
        remove_site_conf
        SITE_ON=0
        SITE_WHY="加上官网以后 nginx 启动不了（多半是 80 端口被别的程序占用）"
        if ! systemctl restart nginx; then
            echo "失败：nginx 没有启动。请把下面这条命令的输出截图发出来："
            echo "    sudo systemctl status nginx --no-pager"
            exit 1
        fi
    else
        echo "失败：nginx 没有启动。请把下面这条命令的输出截图发出来："
        echo "    sudo systemctl status nginx --no-pager"
        exit 1
    fi
fi
sleep 1

fetch() {
    if command -v curl >/dev/null 2>&1; then
        curl -fsS --max-time 5 "$1" 2>/dev/null
    else
        python3 -c "import sys, urllib.request; sys.stdout.write(urllib.request.urlopen(sys.argv[1], timeout=5).read().decode('utf-8', 'replace'))" "$1" 2>/dev/null
    fi
}

# 先把取到的内容整个存下来再看（边取边看的话，看到一半就停，会被误判成“没取到”）
UPDATE_OK=0
ANSWER="$(fetch "http://127.0.0.1:$PORT/ok.txt" || true)"
case "$ANSWER" in
    *"zydesk update server ok"*) UPDATE_OK=1 ;;
esac
SITE_OK=0
if [ "$SITE_ON" = "1" ]; then
    ANSWER="$(fetch "http://127.0.0.1:$SITE_PORT/" || true)"
    case "$ANSWER" in
        *'name="generator" content="zydesk-site 4"'*) SITE_OK=1 ;;
    esac
fi

echo
if [ "$UPDATE_OK" = "1" ]; then
    echo "升级服务：正常，在 $PORT 端口上运行。"
else
    echo "升级服务：没有正常启动。请把下面两条命令的输出截图发出来："
    echo "    sudo systemctl status nginx --no-pager"
    echo "    sudo nginx -t"
fi
if [ "$SITE_OK" = "1" ]; then
    echo "官网：正常，在 $SITE_PORT 端口上运行。"
    echo
    echo "下一步："
    echo "  1. 到腾讯云控制台这台服务器的“防火墙”里，添加一条规则：放行 TCP $SITE_PORT 端口。"
    echo "  2. 用浏览器打开  http://你的服务器IP/  ，就能看到官网。"
    echo "  3. 想改官网上的名字、介绍、标题、备案号、邮箱：编辑 /opt/zydesk/site.conf ，改完运行 sudo zydesk-site 。"
elif [ "$SITE_ON" = "1" ]; then
    echo "官网：配置已经写好，但自检没有通过。请把下面这条命令的输出截图发出来："
    echo "    curl -sI http://127.0.0.1:$SITE_PORT/"
else
    echo "官网：这次没有启用。原因：$SITE_WHY"
    echo "      升级服务不受影响。把这段输出截图发出来，再决定怎么处理。"
fi
if [ "$UPDATE_OK" != "1" ]; then
    exit 1
fi
