# SparrowZz 产品与技术门户

[资源首页](../README.md) · [软件产品介绍](../products/README.md) · [技术文档与案例](../docs/README.md)

SparrowZz 是杭州极简物控科技有限公司的软件产品与技术门户，面向微电网控制器及电力设备厂商。网站使用静态 HTML、CSS 和少量 JavaScript，可直接由 GitHub Pages 提供访问。

## 页面与维护

| 文件 | 职责 |
| --- | --- |
| [首页](../index.html) | 软件产品、主配微一体化、电网案例及参考平台介绍 |
| [开始使用](start.html) | 个人版软件获取、工具选择、入门命令及实际案例入口 |
| [文档中心](library/index.html) | 按产品、计算技术、仿真工具与案例分类的静态阅读页面；支持关键词筛选 |
| `assets/css/portal.css` | 首页、文档中心及阅读页面共享的响应式样式 |
| `assets/js/portal.js` | 文档目录搜索，关闭脚本仍可阅读静态文档 |
| `build_docs.py` | 从纳管的产品、技术和案例 Markdown 生成站内阅读页面，并转换相对链接 |

产品介绍及技术说明在原始 Markdown 中维护。`library/` 为生成目录。实际接口、算法与验收条件仍以原始技术文档为准；产品页面介绍目标形态。仅本地存在的实验证据在阅读页面中保留链接文字并标明资源属性。

公开阅读页面以已安装软件的功能、输入、运行和结果说明为主。开发构建、库级测试与发布维护资料留在源码仓库。对机器生成文档与冻结案例，由生成器提取用户侧说明，避免改变原始合同或文件哈希。生成及一致性检查同时检查公开页面是否含内部编译指令。

## 更新与本地预览

在 SparrowZz 仓库根目录执行：

```bash
python3 -m pip install -r index/requirements.txt
python3 index/build_docs.py
python3 index/build_docs.py --check
python3 -m http.server 8000 --bind 127.0.0.1
```

打开 `http://127.0.0.1:8000/` 预览首页及站内导航。静态文档生成时只读取维护的资源，并使用相对地址以兼容 GitHub Pages 的 `/sparrowzz/` 路径。发布时提交首页、样式、脚本、原始 Markdown 与生成页面。
