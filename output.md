| 时间    | 内容                                                                  |
| ----- | ------------------------------------------------------------------- |
| [ 00:00](jv://open?path=D:\下载\视频笔记\Obsidian笔记\效率笔记→Codex插件实现浏览器自动竞品数据抓取%20%20BV1nbME6yEzN%20星球哥AI.mp4&time=00:00) | 开场：介绍 ***Codex 控制 Chrome 的场景***，面向产***品/运营同学减少重复性数据摘取工作***          |
| [ 00:50](jv://open?path=D:\下载\视频笔记\Obsidian笔记\效率笔记→Codex插件实现浏览器自动竞品数据抓取%20%20BV1nbME6yEzN%20星球哥AI.mp4&time=00:50) | 原理概述：Codex 通过***插件与 Chrome 通信***，实现浏览器自动化操作                         |
| [ 01:36](jv://open?path=D:\下载\视频笔记\Obsidian笔记\效率笔记→Codex插件实现浏览器自动竞品数据抓取%20%20BV1nbME6yEzN%20星球哥AI.mp4&time=01:36) | 前置工作：打开 Codex 新建对话，准备输入指令                                           |
| [ 02:00](jv://open?path=D:\下载\视频笔记\Obsidian笔记\效率笔记→Codex插件实现浏览器自动竞品数据抓取%20%20BV1nbME6yEzN%20星球哥AI.mp4&time=02:00) | 安装插件：在 Chrome 应用商店搜索 "***Codex***" 扩展并安装，建立通信基础                     |
| [ 02:57](jv://open?path=D:\下载\视频笔记\Obsidian笔记\效率笔记→Codex插件实现浏览器自动竞品数据抓取%20%20BV1nbME6yEzN%20星球哥AI.mp4&time=02:57) | 输入指令示例：要求 ***Codex 打开京东、搜索笔记本电脑、按销量排序、提取前 5 款的标题/价格/简介，整理成 Excel*** |
| [ 04:03](jv://open?path=D:\下载\视频笔记\Obsidian笔记\效率笔记→Codex插件实现浏览器自动竞品数据抓取%20%20BV1nbME6yEzN%20星球哥AI.mp4&time=04:03) | 开始执行：Codex 分析***需要使用 Chrome 技能和 Spreadsheet 技能***                   |
| [ 04:49](jv://open?path=D:\下载\视频笔记\Obsidian笔记\效率笔记→Codex插件实现浏览器自动竞品数据抓取%20%20BV1nbME6yEzN%20星球哥AI.mp4&time=04:49) | 连接 ***Chrome 并打开京东首页，需手动授权访问***                                     |
| [ 05:33](jv://open?path=D:\下载\视频笔记\Obsidian笔记\效率笔记→Codex插件实现浏览器自动竞品数据抓取%20%20BV1nbME6yEzN%20星球哥AI.mp4&time=05:33) | Codex 自动跳转至京东主页面，并自动登录（演示账号已登录）                                     |
| [ 05:56](jv://open?path=D:\下载\视频笔记\Obsidian笔记\效率笔记→Codex插件实现浏览器自动竞品数据抓取%20%20BV1nbME6yEzN%20星球哥AI.mp4&time=05:56) | Codex 自动在搜索框输入 "笔记本电脑"，进入商品列表                                       |
| [ 06:06](jv://open?path=D:\下载\视频笔记\Obsidian笔记\效率笔记→Codex插件实现浏览器自动竞品数据抓取%20%20BV1nbME6yEzN%20星球哥AI.mp4&time=06:06) | 定位到"按销量排序"按钮并点击降序排列                                                 |
| [ 06:33](jv://open?path=D:\下载\视频笔记\Obsidian笔记\效率笔记→Codex插件实现浏览器自动竞品数据抓取%20%20BV1nbME6yEzN%20星球哥AI.mp4&time=06:33) | 提取前五个商品卡片的信息（标题、价格、销量等）                                             |
| [ 06:47](jv://open?path=D:\下载\视频笔记\Obsidian笔记\效率笔记→Codex插件实现浏览器自动竞品数据抓取%20%20BV1nbME6yEzN%20星球哥AI.mp4&time=06:47) | 浏览器操作完成，进入数据处理阶段：摘取字段、生成脚本                                          |
| [ 07:35](jv://open?path=D:\下载\视频笔记\Obsidian笔记\效率笔记→Codex插件实现浏览器自动竞品数据抓取%20%20BV1nbME6yEzN%20星球哥AI.mp4&time=07:35) | 创建 Excel 表格，将抓取的数据填入并输出                                             |
| [ 08:00](jv://open?path=D:\下载\视频笔记\Obsidian笔记\效率笔记→Codex插件实现浏览器自动竞品数据抓取%20%20BV1nbME6yEzN%20星球哥AI.mp4&time=08:00) | 结果展示：与网页实际数据一致，前五款商品（机械革命、联想、来酷等）及其价格准确                             |
| [ 08:20](jv://open?path=D:\下载\视频笔记\Obsidian笔记\效率笔记→Codex插件实现浏览器自动竞品数据抓取%20%20BV1nbME6yEzN%20星球哥AI.mp4&time=08:20) | 总结：此方法可替代重复性人工摘取工作，并可进一步设定为定时自动化任务                                  |
| [ 09:08](jv://open?path=D:\下载\视频笔记\Obsidian笔记\效率笔记→Codex插件实现浏览器自动竞品数据抓取%20%20BV1nbME6yEzN%20星球哥AI.mp4&time=09:08) | 预告：自动化的详细设置留待下次讲解                                                   |