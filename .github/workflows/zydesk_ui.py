#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZyDesk 改动脚本（版本 21）。

编译时由 my-windows-build.yml 调用，直接修改官方源码：
  1. 主色从蓝色改成青绿色
  2. 主界面换成新布局：左侧菜单 + “本设备”卡片 + “远程控制设备”卡片 + 设备列表
  3. 设备卡片上加一个小铅笔，可以给设备随便起备注名
  4. “关于”页：开源说明收进一个入口，点开才显示（版本 6 起见第 15 条）
  5. 主窗口最小 900x600（新布局需要更宽的窗口）
  6. 新界面文字的中文翻译
  7. （版本 2）“允许远程本设备”开关：后台服务在运行时只是暂停/恢复，
     不再卸掉服务，所以窗口不会关掉重开；右下角菜单里不再有“停止服务”
  8. （版本 2）自动升级：去自己的服务器检查新版本、只认自己的签名钥匙、
     有新版本时弹窗提示，点“立即更新”就自动下载安装
  9. （版本 3）修正“升级后还提示同一个版本”：
     - 只有已安装的那一份才检查升级。双击下载的 exe 打开的那一份运行在临时解压
       文件夹里，从它发起升级会和升级程序抢同一个文件夹，装出半新半旧的程序
     - 电脑上已经装了同一版或更新的版本时，双击下载的 exe 直接打开已安装的那一份
     - 升级时只要有一个文件没写进去，就停下来报错，不再拿不完整的文件去安装
 10. （版本 4）右下角图标常驻，关窗口不等于退出：
     - 后台服务和右下角图标不再因为“已暂停”而在安装/升级时被去掉；
       已安装的那一份每次打开主界面都会把图标带起来
     - 右下角菜单：打开主界面 / 退出。退出 = 暂停被远程 + 关掉窗口 + 图标消失，
       不卸载后台服务，所以不需要管理员确认；下次打开软件（或开机登录）自动恢复。
       自己用主界面上的开关关掉的，不会被自动打开
     - （版本 5 起，没安装或装的是旧版时不再弹提示，改成直接进入安装界面，见第 12 条）
     - 升级提示里“当前版本”和“新版本”相同时，改成说明“上次升级没换完整，再升级一次”
 11. （版本 4）整体换成自己的外观：标题栏、按钮、输入框、弹窗、提示、菜单、滚动条、
     设置页、设备卡片、远程工具栏、被控端小窗、安装页、升级进度条
 12. （版本 5）安装流程改成常见的样子：
     - 双击下载的 exe：没装过 -> 直接进入安装界面；装的是旧版 -> 进入安装界面（按钮是
       “立即更新”）；装的是同一版或更新的 -> 直接打开已安装的那一份
     - 安装界面：图标、名字、版本号、一个主按钮，旁边是“免安装运行”
       （版本 6 起安装位置直接显示在界面上，见第 14 条）
     - 在系统的权限确认框里点了“否”、或者安装没成功，会回到安装界面，不再直接消失
     - “程序和功能”里显示的版本号改成自己的版本号；系统提示框的标题改成软件自己的名字
 13. （版本 5）全套用语换成行业里通用的说法：本设备、设备代码、临时密码、安全密码、
     允许远程本设备、远程控制设备、连接、最近连接、隐私屏、立即更新、暂不更新……
     升级/更新统一叫“更新”。空列表不再显示哭脸图标
 14. （版本 6）安装界面分成三步，和常见的安装程序一样：
     - 第一步：安装位置（直接显示，可以更改）、快捷方式选项、“立即安装”
     - 第二步：正在安装（进度条）
     - 第三步：安装完成，显示装到了哪个文件夹，可以“打开安装位置”，点“立即体验”才打开软件
 15. （版本 6）“关于”页重做：图标、名字、版本号、“检查更新”按钮；
     “开源软件声明”和“技术信息”（构建日期、指纹、设备代码）放在页面最下面的小字链接里。
     “开源软件声明”这个入口可以在编译时选择不显示（环境变量 ZY_ABOUT_OSS=0），
     那时这些声明只随安装目录里的 LICENSE.txt / NOTICE.txt 和安装界面的协议链接提供
 16. （版本 6）设置不再是标题栏上的第二个标签页，而是主窗口左侧菜单“设置”对应的一页；
     设置 -> 常规 里可以开关“启动时检查软件更新”
 17. （版本 7）安装时的权限确认显示软件自己的名字：
     - 点“立即安装”时，系统的权限确认框里显示的是本软件，不再是“Windows 命令处理程序”；
       安装由本软件的一个不带窗口的“助手”进程以管理员权限完成，安装界面本身、
       装完后启动的右下角图标和主界面仍然是普通权限
     - 安装界面上不再有“如果系统弹出权限确认……”那句提示
     - 《软件许可协议》在安装窗口里直接显示（内容是随软件带的 NOTICE.txt 和 LICENSE.txt），
       不再跳转到外部网页
     - 文件名里带 _Lite / -Lite / Portable 的那一份是“免安装版”：双击直接运行，不进安装界面
 18. （版本 7）卸载：先问一句“确定要卸载吗”；权限确认框里显示的是本软件；
     卸载过程不再闪出黑色的命令行窗口；顺带删掉安装包解压时留在
     %LOCALAPPDATA% 下的那个文件夹；开始菜单和安装目录里的卸载入口用界面语言命名（卸载 xxx）
 19. （版本 7）双击安装包后最先出现的那个小窗（解压时）：紫灰色 + “Loading...”
     改成青绿色 + “正在加载...”
 20. （版本 7）面向客户的清理（都可以在编译时改回去）：
     - ZY_HIDE_ACCOUNT=1（默认）：账号后台搭好之前，不显示登录、“我的设备”、“可访问的设备”
     - ZY_LOCK_SERVER=1：服务器已经内置时，设置里不显示服务器地址、WebSocket、
       “允许回退到不安全的 TLS”“禁用 UDP”这几项；改安装包的文件名也不能再把软件指向别的服务器
     - 下载更新时留在临时文件夹里的旧安装包，过一小时后会被清掉
 21. （版本 7）文字再过一遍：统一称呼“您”，“提权 / UAC / 打洞”等说法换成普通用户看得懂的话
 22. （版本 8）当前服务器用不了的几项，在 ZY_LOCK_SERVER=1 的版本里一并不显示：
     - 设置 -> 安全 里的“更改设备代码”（开源版服务器不支持，点了只会提示“服务器暂不支持”）
     - 设置 -> 常规 -> 其他 里的“启用 WebRTC 直连”（服务器不转发它需要的信息，开不开都一样。
       UDP 和 IPv6 直连从版本 10 起可以用了，见第 28 条）
     - 设置 -> 安全 -> 双重认证 里的“Telegram 机器人”（要直接访问 Telegram）
     设备卡片右键菜单里的“WOL”翻译成“局域网唤醒”
 23. （版本 8）设置 -> 常规 -> 其他 里重新提供“自动更新”这个选项（默认不勾，和官方一样）。
     勾上以后，后台服务会在没有远程连接的时候自己下载、校验、安装新版本，不弹权限确认；
     启动时也不再弹“发现新版本”
 24. （版本 8）安装包解压时留在 %LOCALAPPDATA% 下的那个文件夹，装好以后会自动清掉：
     没有程序正在从里面运行、并且安装包最近 10 分钟没有被用过，才会清
 25. （版本 8）“关于”页可以显示“官方网站”链接（环境变量 ZY_WEBSITE；不给就不显示）
 26. （版本 9）设置 -> 安全、设置 -> 网络 这两页不再先要点“解锁安全设置 / 解锁网络设置”
     并在系统的权限确认窗口里点“是”，打开就能改。
     想给设置加一道锁的用户，可以在 设置 -> 安全 里勾“使用 PIN 码保护设置”：
     设了 PIN 码以后，这两页（以及主界面上的安全密码）要先输入 PIN 码才能改。
 27. （版本 9）安全密码直接在主界面上设置、修改、删除，不再跳到设置页：
     “本设备”里临时密码下面多一栏“安全密码”，显示“已设置 / 未设置”，右边是“设置 / 修改”按钮。
     原来只接受临时密码的，设好安全密码后自动改成两种密码都接受。
     和设置页一样，设了 PIN 码的先问 PIN 码
 28. （版本 10）距离远、会丢包的线路（比如国内和欧洲之间）也要流畅：
     - 新文件 src/zy_link.rs：走 UDP 传输时，由软件自己决定什么时候发、哪些要补发；
       线路会丢包时，顺带多发少量“修复包”，丢了的数据大多不用重新要就能还原。
       线路窄的时候会自己放慢，不会把几秒钟的画面堆在路上
     - 新文件 src/zy_relay.rs：到中继服务器的连接。线路短的照旧用 TCP；
       线路长的（连上要 80 毫秒以上）同时试 UDP，通了就用 UDP，不通自动用 TCP
     - UDP 直连、IPv6 直连默认打开（需要配套的服务器程序，见 zydesk_server.py；
       服务器还是旧的也没关系，会自动用原来的方式），并在 设置 -> 常规 -> 其他 里给出开关。
       “启用 UDP 传输”关闭后，从本机发起的和连到本机的远程连接都只用 TCP
     - 两种方式都能连上时：距离远的优先用 UDP，能直连的优先直连
     和旧版本互相连接不受影响
 29. （版本 11）电脑正被远程控制时，它自己的 ZyDesk 窗口不再变灰、不再锁住：
     - 主界面、设置页、连接提示小窗里的聊天栏，远程的人都能照常操作（包括设置安全密码）；
       设置 -> 安全 里的“允许远程修改配置”没有用处了，去掉。
       想给设置加一道锁的用户，用第 26 条的 PIN 码
     - 正被远程控制时，关掉“允许远程本设备”、在设置里暂停“远程服务”、右下角图标点“退出”，
       都先说明后果再问一句：这三样一关，连接马上断开，要有人到那台电脑跟前才能重新打开
     - 没有动的：连接提示小窗里的“接受”和各项权限按钮，仍然只认那台电脑自己的鼠标
       （远程的人不能替对方同意连接；那里本来就不变灰）
 30. （版本 12）远程画面更流畅，最高 60 帧：
     - 新文件 src/zy_smooth.rs：什么时候取下一帧、每帧用多少数据、各步花了多少时间
     - 被控电脑抓到一帧画面后，复制一份就马上还给 Windows，不再等压缩完才还。以前处理
       一帧只要比屏幕刷新一次（约 17 毫秒）长一点，就会每隔一帧丢一帧，设多高都只有 30 帧
     - Intel 显卡压缩画面时，先用它专门的“低功耗”电路（快好几倍），没有的再用原来的方式、
       选最快一档。这一处改的是编译时下载的 hwcodec 库，由新文件 res/zy_encoder.py 在编译前改好
     - 编码选“自动”时，H265 在那台电脑上跟不上，就自动改用 H264；改了也没变快就换回来
     - 远程期间，几毫秒的等待真的只等几毫秒（Windows 默认 15.6 毫秒才走一格）
     - 没有手动设过帧率的：显卡压缩时上限 60 帧，处理器压缩时 30 帧。帧数多了，
       每帧的数据相应减少，总流量不变；画面停下来时马上恢复，文字照样清楚
     - 日志里每隔一段时间写一行各步的用时（以 smooth: 开头），画面不顺时看它就知道慢在哪一步
     - 第一次连接某台电脑时，直连试 4 到 6 秒不通就改走中继，以前要等 18 秒
 31. （版本 14；版本 13 作废）直连时画面更顺，主要针对同一个国家里的两台电脑：
     - 线路上丢一个包，以前要等 50 毫秒左右才补上，这期间画面停住。现在往返 60 毫秒以内的
       线路总是随画面多发少量“修复包”，丢了当场还原；还缺的，收到的一方马上来要。
       线路没有余量时（多发会造成排队）自动停发。往返 60 毫秒以上的线路和以前一样
     - 直连时 UDP 和 TCP 都通的，优先用 UDP（以前只有远线路才这样）；同一个局域网仍用 TCP
     - 控制端按画面抓到的时间间隔来显示：大的画面到得晚、小的到得早，以前一到就显示，
       看着时停时跳。停顿之后的第一张总是立刻显示；连续滑动时最多多等 25 毫秒，平均约 5 毫秒
 32. （版本 15）延迟不再偶尔跳到几百、上千毫秒：
     - 原因是数据在路上排队：整个画面突然变化时，那一张特别大（实测可以有 600 kB）；码率
       调得比线路能传的还高时，每一张都多出来一点。排在后面的画面和鼠标都要等它们
     - 被控端随画面不断提问，控制端马上回答（旧版本的控制端也会）。回答比平时晚 80 毫秒
       以上，就先不取下一帧。从回答的间隔还能算出线路实际能传多少，压缩时不超过它，线路
       空出来了再慢慢加上去。所以码率可以一直开高，线路窄的时候会自动降下来。往返 60 毫秒
       以上的线路从版本 16 起也用，见下面
     - 一张画面最多占用线路十分之一秒左右（至少 80 kB，比滑动时需要的多）。先到的那张会
       略糊一点，随后马上补清楚。Intel、NVIDIA、AMD 显卡在 res/zy_encoder.py 里改，处理器
       压缩的 VP9 在 vpxcodec.rs 里改。往返 5 毫秒以内（同一个局域网）不限制
     - 没有可用显卡、只能用处理器压缩（VP9）的电脑：改用适合屏幕内容的方式，帧数和清晰度
       都明显提高
     - 同一个国家里经过服务器中转时也优先用 UDP（以前只有远线路才用），丢包或短暂中断之后
       恢复得比 TCP 快；中断之后最多隔 0.1 秒就再试一次
     - 远程期间，让 Windows 的 Wi-Fi 不去搜索别的网络：搜索的时候收发会停 100 毫秒以上。
       断开以后恢复原样
     - 日志里 smooth: 开头的那一行，后面多了每张画面有多大（kB）、线路能传多少
 33. （版本 16）跨国远程更顺：
     - 跨国线路丢包常常一连丢好几个。以前的“修复包”只管一小组数据包，连着丢就还原不了，要等
       对方重发，一来一回四分之一秒，画面就停一下；丢得少于百分之二时干脆不发修复包，每丢
       一个都要停。现在每个修复包都管最近 0.15 秒发出去的全部数据包，丢了的靠后面几帧带来的
       修复包就能还原，多数在 20 到 50 毫秒以内。收的一方不断报告丢了多少、等了几次，发的一方
       据此决定多发多少，线路满了就自动少发。国内的短线路也用，另外还会马上来要
     - 要两端都是新版本才用新办法；经过服务器中转时，服务器程序也要换成版本 2
       （zydesk_server.py）。有一端是旧版本，就还用原来的办法
     - 远线路上码率也会自动跟着线路走：只要所有回答都晚了，就说明有数据在排队，这时每毫秒能
       到多少就是线路能传多少，压缩时不超过它。以前码率调得比线路能传的还高时，延迟会到
       两三秒。偶尔一个回答来晚，只是丢了包，不算
     - 远线路上打开窗口、切换页面：第一张画面更小（线路 0.11 秒的量，30 到 80 kB），更快看到，
       随后补清楚
     - 日志里 UDP with 开头的一行，连着的时候每分钟记一次，后面多了等了几次丢失的数据包
 34. （版本 17）上下滑动页面时画面不糊、延迟不跳：
     - 页面滑动时，用 H265 / H264 压缩往往认不出“只是移动了”，大半张画面要重新压缩，线路窄的
       时候不是晚到，就是变糊。处理器压缩的 AV1 按屏幕内容来压缩，只传新露出来的那一条：同样的
       滑动在模拟里测，数据量是一半到六分之一，还更清楚。所以编解码选“自动”时，改成优先用 AV1
     - 要被控端的处理器够快：至少 4 个线程、内存大于 4 GB，第一次启动时还会实际测一次。远程时
       压缩一张要 20 毫秒以上（按 60 帧算，线路窄时 30 毫秒），就自动改由显卡压缩；线路宽、又
       一直在放视频时也是。画面停下来以后再换回 AV1
     - 新文件 src/zy_sharp.rs：每张画面多清楚，一张一张地决定。先看这张里有多少是新的、有多少
       只是上下移动了，算出它会有多大；来得及就用最清楚的一档，来不及才粗一点，线路一空出来就
       从上到下补清楚。编码器自带的码率控制是给视频设计的，换一次画面要糊好几秒，滑动时也不均匀
     - 拖着滚动条飞快翻页时，窄的线路用最粗的一档也传不过来，画面会越来越晚。这时新露出来的
       部分先柔化再压缩，数据量是一半到四分之一，画面跟得上手；慢下来或者停下来，马上变清楚。
       一下子换成内容特别多的页面时，第一张也这样
     - 编码器为了快会走捷径：没变化的地方只要平均差得不多就跳过。先糊后清的画面因此会缺细线条，
       偶尔还有一小块颜色不对，停下来也不会恢复。现在补清楚的时候让它每一处都看；画面停下
       0.15 秒后，再拿它压缩出来的画面和屏幕对一遍，漏掉的地方单独补发（通常不到 1 kB）
     - 传输的部分（src/zy_link.rs）：以前隔十来秒就停下来重新量一次往返时间，量的 0.2 秒里只用
       一半的速度；停顿之后只有几张小画面时，还会以为线路变慢了，接着来的大画面就传得慢。延迟
       因此偶尔跳高一两百毫秒。现在不会了。经过服务器中转时，服务器程序也要换成版本 3
     - 被控端是新版本就有效果，控制端是旧版本也能连、也能看到
     - 日志里 smooth: 开头的一行，用 AV1 时后面多了 step：实际用的一档和想要的一档，越小越清楚；
       coarser 和 soft 是有百分之几的画面比想要的粗、带着柔化的部分；mended 是补发了几次漏掉的地方
 35. （版本 18）更多网络能直连：
     - 公司的路由器常常给每个目的地换一个端口，服务器看到的端口对另一台电脑就没有用。以前遇到
       这种路由器直接走中转，现在照样先试直连（src/zy_punch.rs）：对方从哪个端口发来都接受，
       还试一试旁边的几个端口，因为很多路由器只是顺着用下一个
     - 另一边的路由器（多半在家里）支持 UPnP 的，请它在建立连接的这一会儿把这一个端口打开
       （src/zy_router.rs）。连上 15 秒后关掉，没连上马上关掉；程序没来得及关，路由器 2 分钟后
       也会自己关。只问自己网络里的路由器，只开这一次连接用的端口。家里有两层的（运营商的光猫
       后面再接自己的路由器），两层都请
     - 两边都要是新版本。两边的路由器都换端口，或者家里那边既不支持 UPnP 又不肯放行的，仍走中转
     - 中转总是先准备好。直连还在试的时候，中转最多等 1.8 秒；和同一台电脑连着 3 次没能直连，
       以后只等 0.7 秒。以前有的路由器会让中转抢在直连前面
     - 请求或回答在路上丢了，1 秒后就再问一次，以前是 3 秒
     - “显示连接质量”里的文字跟随界面语言，多了一行“连接方式”：直连或中继
     - 日志里 direct way over UDP 和 router: 开头的几行，说的是直连是怎么接通的
 36. （版本 19）公司的路由器后面也能直连：
     - 有一类公司路由器，端口是一个接一个往下发的（实测的一台从低的一头往上、高的一头往下轮流
       发），公司里所有人的连接都在用，每秒被占走一两百个。服务器看到的那个端口，等另一台电脑来
       找的时候早就过去了。版本 18 只从一个接口试了紧挨着的 64 个端口，碰上的机会很小
     - 现在，在这种路由器后面的一方同时开出多个接口：先开 7 个，以后每 25 毫秒加 1 个，最多
       40 个，每个都会拿到路由器当时发到的那个端口。路由器不换端口的另一方，向服务器看到的
       端口两边逐个试过去，先近后远，最远到 384 个；它自己的路由器随后会放行从这些端口回来的
       数据。两边哪个先到都能接通，接通后用接通的那个接口，其余的关掉（src/zy_punch.rs）
     - 被控端回答服务器之前，以前总要先和服务器另连一次来确认地址，跨国要多花 0.2 秒，这个包丢了
       要多花 1 秒，这段时间里对方的路由器又往前走了。服务器只有一个地址时不再确认
     - 请求在路上丢了、要再问一次时，报上路由器眼下发到的端口，而不是一两秒以前的
     - 对同一个地址连着 3 次没找到直连的路，以后只试最近的 64 个端口：对随机发端口的路由器，
       试得再多也没有用。找到一次就恢复
     - 两边都要是新版本；有一边是旧版本时和版本 18 一样。两边的路由器都换端口的，仍走中转
     - 日志里多了几行：router: new sockets got the ports 是路由器眼下发到哪两个端口、一秒钟后又
       到了哪里；direct way over UDP found 后面是第几个接口接通的、离服务器看到的端口有多远；
       没接通时是 direct way over UDP not found，或者 stopped（中转先准备好了）
 37. （版本 20）主控端不再把 AV1 “整场关掉”，线路窄时被控端也不再改用显卡编码：
     - 实测的经过（1.0.20，被控电脑在欧洲，经服务器中转）：主控端一瞬间有 120 张 AV1 画面解不
       出来，程序随即认定“这台电脑解不了 AV1”，通知对方改用显卡的 H264。这个认定跟着窗口走，
       在同一个窗口里重新连接也还是 H264，直到关掉窗口。显卡的 H264 压不小：滚动网页时每张
       5 到 11 kB（已经压到最低画质），AV1 每张 1 到 3 kB；每秒四五十张，超过了 3 Mbps 的
       服务器出口，于是一直排队、丢包，又卡又糊
     - 原因在等待解码的那一排画面上。画面是一张接一张的，除了“完整画面”，每一张都要靠前一张
       才能解。这一排最多放 120 张；来得比解得快（帧率设到 120、解码跟不上，或者线路停了一下
       又一起涌到）就会放满。以前放满时丢掉最早的一张，后面的就全解不了；连错 3 张就放弃这种格式
     - 现在放满时不动已经排着的，放不下的那一张和它后面的都不要，同时向对方要一张完整画面
       （最多每秒要一次），完整画面到了再接着排（src/zy_smooth.rs 的 Waiting）
     - 解码器是新建的、或者刚有一张没解出来时，只给它完整画面，中间的不给；只有完整画面解不
       出来，才算这种格式不能用（src/zy_smooth.rs 的 Chain）。在同一个窗口里重新连接时，放弃过
       的 AV1、VP9 会再试一次（显卡解码的 H264、H265 不再试：不行的显卡再试也不行）
     - 被控端：线路窄的时候（线路每秒传不到 800 kB，或者是远线路、还不知道能传多少），AV1
       再慢也不换成显卡编码，处理器一秒能压几张就发几张；正轮到显卡时发现线路窄，马上换回
       AV1。以前帧率设到 120 时，AV1 每张要在 10 毫秒内压完，压不完就换显卡，跨国中转时正好
       撞上上面的问题。线路宽的（局域网、直连的宽带）和以前一样
     - 日志里多了 decoder: 开头的几行：放不下了、要了完整画面、过了多久又接上、中间少了几张
 38. （版本 21）截图之后不再卡住十几秒（大的剪贴板内容分块发）：
     - 实测的经过（1.0.22，同时连着两台电脑，经 3 Mbps 的服务器中转）：在主控电脑上截一张图，
       两个远程都卡住十几秒，连欧洲的那个还断开重连了一次。截图在剪贴板里，剪贴板一变，软件
       就把它整个发给每一个连着的远程：一张 1812×770 的截图，原始像素压缩后 1.8 MB，另带一份
       PNG 1.4 MB，一共 3.2 MB，作为一条消息发出去
     - 这条消息和键盘、鼠标、“画面收到了”的应答走同一条通道，排在它后面的都要等它传完。
       被控端收不到应答就不再发新画面，于是画面停住；超过 30 秒，被控端当作断线，把连接
       关掉。反过来也一样：在被控电脑上复制一张大图，它排在画面前面，画面要等它传完
     - 现在超过 32 kB 的剪贴板内容切成 16 kB 一块，发一块、对方答一声，没答复的最多两块
       （两台电脑离得近、往返不到 100 毫秒时一块）。每发一块，就轮到别的事情：读对方发来
       的画面、发键盘鼠标、发画面。两个方向都是这样（src/zy_parts.rs 的 Lane）
     - 图片只发一份：对方是 Windows 或 Linux 时 PNG 不发了，对方会用原始像素自己生成一份，
       粘贴出来和以前一样。原始像素先把每一行写成“和上一行的差”再压缩，照片、壁纸类的画面
       能小一半，文字类的差不多，哪种小用哪种。上面那张截图从 3.2 MB 降到 1.4 MB
     - 主控端：一个远程窗口超过 3 分钟没有动过鼠标键盘，大的剪贴板内容先不发给它，等在
       这个窗口里一动鼠标或按键再发。文字这样的小内容照旧立刻发给所有窗口
     - 新的剪贴板内容会顶掉还没发完的旧内容
     - 只在两边都是这一版时才这样做（登录时互相告知）；对方是旧版本时，除了不再多发那份
       PNG，和以前完全一样
     - 模拟线路上的结果（单程 100 毫秒、丢包 18%、出口 3 Mbps，被控电脑的屏幕一直在滚动，
       复制一张 1920×1080 的壁纸类截图）：以前画面当即停住，30 秒后连接被关掉；现在画面
       照常（每秒 25 张上下），截图 15 到 17 秒传到，其间键鼠的延迟大多在 0.21 到 0.28 秒。
       网页类截图（以前 894 kB，现在 263 kB）3 秒多传到
     - 日志里多了 parts: 开头的几行：多大、分了几块、多久传到、是不是在等窗口被使用

每一处都是“找到原文 -> 换成新文”。原文找不到、或者次数不对时，脚本会报错停下，
不会编出改了一半的东西。它只改这次编译用的临时副本，不改仓库里的源码。

需要的环境变量（由编译脚本给出）：
  GITHUB_REPOSITORY   仓库名，用来生成源代码地址
  ZY_VERSION          这次编译的版本号，如 1.0.12
  ZY_UPDATE_PUBKEY    升级签名钥匙的“公开部分”（64 位十六进制）；没有就不启用自动升级
  ZY_ABOUT_OSS        “关于”页显不显示“开源软件声明”入口：1 显示（默认），0 不显示
  ZY_HIDE_ACCOUNT     1（默认）不显示账号相关的入口；0 显示
  ZY_LOCK_SERVER      1 不显示服务器设置和当前服务器用不了的几项、不认文件名里的服务器；0（默认）和官方一样
  ZY_WEBSITE          官网地址，如 https://www.example.com；给了以后“关于”页显示“官方网站”

本文件和它改出来的界面代码一样，按 GNU AGPL-3.0 许可发布。
"""
import base64
import hashlib
import os
import re
import sys

UI_VERSION = "21"

ROOT = os.environ.get("ZY_ROOT", ".")

HOME = "flutter/lib/desktop/pages/desktop_home_page.dart"
CONN = "flutter/lib/desktop/pages/connection_page.dart"
CARD = "flutter/lib/common/widgets/peer_card.dart"
SETTING = "flutter/lib/desktop/pages/desktop_setting_page.dart"
COMMON = "flutter/lib/common.dart"
MAIN = "flutter/lib/main.dart"
CN = "src/lang/cn.rs"
RS_COMMON = "src/common.rs"
RS_ARTIFACT = "src/updater/artifact.rs"
RS_HTTP = "src/hbbs_http/http_client.rs"
RS_META = "src/update_metadata.rs"
RS_UI = "src/ui_interface.rs"
RS_TRAY = "src/tray.rs"
RS_MAIN = "src/core_main.rs"
PK_MAIN = "libs/portable/src/main.rs"
PK_READER = "libs/portable/src/bin_reader.rs"
RS_WIN = "src/platform/windows.rs"
TABBAR = "flutter/lib/desktop/widgets/tabbar_widget.dart"
PEERTAB = "flutter/lib/common/widgets/peer_tab_page.dart"
TOOLBAR = "flutter/lib/desktop/widgets/remote_toolbar.dart"
CMPAGE = "flutter/lib/desktop/pages/server_page.dart"
INSTALL = "flutter/lib/desktop/pages/install_page.dart"
UPDPROG = "flutter/lib/desktop/widgets/update_progress.dart"
PEERSVIEW = "flutter/lib/common/widgets/peers_view.dart"
RUNNER = "flutter/windows/runner/main.cpp"
TABPAGE = "flutter/lib/desktop/pages/desktop_tab_page.dart"
RS_FFI = "src/flutter_ffi.rs"
RS_CLIENT = "src/client.rs"
RS_SERVER = "src/server.rs"
RS_KCP = "src/kcp_stream.rs"
RS_LIB = "src/lib.rs"
RS_MEDIATOR = "src/rendezvous_mediator.rs"
PK_UI = "libs/portable/src/ui.rs"
PK_LABEL = "libs/portable/src/res/label.png"
RS_VIDEO = "src/server/video_service.rs"
RS_QOS = "src/server/video_qos.rs"
RS_LOOP = "src/client/io_loop.rs"
RS_SESSION = "src/ui_session_interface.rs"
SC_DXGI = "libs/scrap/src/dxgi/mod.rs"
SC_CODEC = "libs/scrap/src/common/codec.rs"
SC_VPX = "libs/scrap/src/common/vpxcodec.rs"
SC_AOM = "libs/scrap/src/common/aom.rs"
OVERLAY = "flutter/lib/common/widgets/overlay.dart"
RS_REFRESH = "src/server/video_service/static_refresh.rs"
RS_CONN = "src/server/connection.rs"
RS_CLIP = "src/clipboard.rs"
RS_PROTO = "libs/base/protos/message.proto"
CONSTS = "flutter/lib/consts.dart"
BUILD_PY = "build.py"
# 官方的子仓库。只检查界面代码的那个任务不下载它，那时这一处跳过（见 main）
HBB_DIR = "libs/hbb_common"
HBB_CONFIG = HBB_DIR + "/src/config.rs"
HBB_UDP = HBB_DIR + "/src/udp.rs"

PATCHES = []


def patch(path, what, old, new, count=1):
    """count：原文应当出现的次数（全部替换）。"""
    PATCHES.append((path, what, old, new, count))


# ---------------------------------------------------------------- 1. 颜色

patch(COMMON, "主色改成青绿色", r"""  static const Color accent = Color(0xFF0071FF);
  static const Color accent50 = Color(0x770071FF);
  static const Color accent80 = Color(0xAA0071FF);
""", r"""  static const Color accent = Color(0xFF087A72);
  static const Color accent50 = Color(0x77087A72);
  static const Color accent80 = Color(0xAA087A72);
""")

patch(COMMON, "按钮颜色", r"""  static const Color button = Color(0xFF2C8CFF);
""", r"""  static const Color button = Color(0xFF087A72);
""")

patch(COMMON, "浅色主题的主色", r"""        primary: Colors.blue, secondary: accent, background: grayBg),
""", r"""        primary: accent, secondary: accent, background: grayBg),
""")

patch(COMMON, "深色主题的主色", r"""      primary: Colors.blue,
      secondary: accent,
""", r"""      primary: accent,
      secondary: accent,
""")

patch(COMMON, "不显示“由 RustDesk 提供支持”", r"""  if (bind.mainGetBuildinOption(key: "hide-powered-by-me") == 'Y') {
    return SizedBox.shrink();
  }
""", r"""  if (true) {
    return SizedBox.shrink();
  }
""")

# ---------------------------------------------------------------- 2. 主窗口大小

patch(MAIN, "主窗口最小尺寸", r"""    // Restore the location of the main window before window hide or show.
    await restoreWindowPosition(WindowType.Main);
""", r"""    // ZyDesk: the new home layout needs a wider window.
    if (!bind.isIncomingOnly()) {
      await windowManager.setMinimumSize(const Size(900, 600));
    }
    // Restore the location of the main window before window hide or show.
    await restoreWindowPosition(WindowType.Main);
    if (!bind.isIncomingOnly()) {
      final zySize = await windowManager.getSize();
      if (zySize.width < 900 || zySize.height < 600) {
        await windowManager.setSize(const Size(1000, 680));
      }
    }
""")

# ---------------------------------------------------------------- 3. 主界面

patch(HOME, "主界面：新增状态变量", r"""  bool isCardClosed = false;

  final RxBool _editHover = false.obs;
""", r"""  bool isCardClosed = false;

  // ZyDesk: 0 remote control, 1 device list, 2 membership, 3 settings.
  int _zyNav = 0;
  // The settings page to open first when "Settings" is shown.
  SettingsTabKey _zySettingsTab = SettingsTabKey.general;
  // The home page that is on screen, for DesktopHomePage.zyShowSettings().
  static _DesktopHomePageState? _zyCurrent;
  final RxBool _zyShowPwd = false.obs;
  // ZyDesk: counts the once-a-second refreshes (see initState).
  int _zyPermTick = 0;
  // ZyDesk: "new version" popup, shown once per start.
  Worker? _zyUpdateWorker;
  bool _zyUpdatePrompted = false;

  final RxBool _editHover = false.obs;
""")

patch(HOME, "主界面：启动时留意有没有新版本", r"""    super.initState();
    _updateTimer = periodic_immediate(const Duration(seconds: 1), () async {
""", r"""    super.initState();
    _zyCurrent = this;
    _zyUpdateWorker = ever<String>(stateGlobal.updateUrl, (String url) {
      _zyPromptUpdate(url);
    });
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _zyPromptUpdate(stateGlobal.updateUrl.value);
    });
    _updateTimer = periodic_immediate(const Duration(seconds: 1), () async {
""")

patch(HOME, "主界面：每 5 秒看一次有没有设置安全密码", r"""    _updateTimer = periodic_immediate(const Duration(seconds: 1), () async {
      await gFFI.serverModel.fetchID();
""", r"""    _updateTimer = periodic_immediate(const Duration(seconds: 1), () async {
      await gFFI.serverModel.fetchID();
      // ZyDesk: the home page shows whether a permanent password is set. It can
      // also be set or removed in Settings, so look again every five seconds.
      // Not awaited: the rest of this refresh must not wait for it.
      if (_zyPermTick++ % 5 == 0) {
        unawaited(zyRefreshPermanentPasswordSet());
      }
""")

patch(HOME, "设置安全密码的窗口关闭后，主界面马上更新“已设置 / 未设置”", r"""      onSubmit: canSubmit ? submit : null,
      onCancel: close,
    );
  });
}
""", r"""      onSubmit: canSubmit ? submit : null,
      onCancel: close,
    );
  }).whenComplete(zyRefreshPermanentPasswordSet);
}
""")

patch(HOME, "主界面：关闭时停止留意", r"""    _uniLinksSubscription?.cancel();
    Get.delete<RxBool>(tag: 'stop-service');
""", r"""    _uniLinksSubscription?.cancel();
    _zyUpdateWorker?.dispose();
    if (_zyCurrent == this) {
      _zyCurrent = null;
    }
    Get.delete<RxBool>(tag: 'stop-service');
""")

patch(HOME, "主界面：升级卡片对改了名字的版本也显示", r"""    if (!bind.isCustomClient() &&
        updateUrl.isNotEmpty &&
        !isCardClosed &&
        bind.mainUriPrefixSync().contains('rustdesk')) {
""", r"""    if (updateUrl.isNotEmpty && !isCardClosed && bind.mainIsInstalled()) {
""")

patch(HOME, "主界面：升级卡片不再链接到 RustDesk 的发布页", r"""          closeButton: true,
          help: isToUpdate ? 'Changelog' : null,
          link: isToUpdate
              ? 'https://github.com/rustdesk/rustdesk/releases/tag/${bind.mainGetNewVersion()}'
              : null);
""", r"""          closeButton: true,
          help: null,
          link: null);
""")

patch(HOME, "主界面：更新卡片的按钮文字", r"""      String btnText = isToUpdate ? 'Update' : 'Download';
""", r"""      String btnText = isToUpdate ? 'Update now' : 'Download';
""")

patch(HOME, "主界面：更新卡片的标题和内容", r"""      return buildInstallCard(
          "Status",
          "${translate("new-version-of-{${bind.mainGetAppNameSync()}}-tip")} (${bind.mainGetNewVersion()}).",
          btnText,
""", r"""      return buildInstallCard(
          "New version available",
          "${translate('New version')} ${bind.mainGetNewVersion()}",
          btnText,
""")

patch(HOME, "主界面：“已安装的版本较旧”卡片的标题", r"""            "Status", "Your installation is lower version.", "Click to upgrade",
""", r"""            "Prompt", "Your installation is lower version.", "Click to upgrade",
""")

patch(HOME, "主界面：使用新布局", r"""    super.build(context);
    final isIncomingOnly = bind.isIncomingOnly();
    return _buildBlock(
        child: Row(
""", r"""    super.build(context);
    final isIncomingOnly = bind.isIncomingOnly();
    if (!isIncomingOnly && !bind.isOutgoingOnly()) {
      return _buildBlock(child: buildZyHome(context));
    }
    return _buildBlock(
        child: Row(
""")

patch(HOME, "主界面：提示卡片的颜色", r"""                colors: [
                  Color.fromARGB(255, 226, 66, 188),
                  Color.fromARGB(255, 244, 114, 124),
                ],
""", r"""                colors: [
                  Color(0xFF087A72),
                  Color(0xFF0B9A8D),
                ],
""")

patch(HOME, "主界面：新布局的代码", r"""  buildRightPane(BuildContext context) {
    return Container(
      color: Theme.of(context).scaffoldBackgroundColor,
      child: ConnectionPage(),
    );
  }
""", r"""  buildRightPane(BuildContext context) {
    return Container(
      color: Theme.of(context).scaffoldBackgroundColor,
      child: ConnectionPage(),
    );
  }

  // ---------------- ZyDesk home layout ----------------

  Widget buildZyHome(BuildContext context) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        buildZySidebar(context),
        const VerticalDivider(width: 1),
        Expanded(
          child: Stack(
            fit: StackFit.expand,
            children: [
              // The connection page stays mounted: it owns the window
              // listener and the remote ID controllers.
              Offstage(
                offstage: _zyNav >= 2,
                child: Container(
                  color: Theme.of(context).scaffoldBackgroundColor,
                  child: ConnectionPage(
                    leading: buildZyThisPcCard(context),
                    showTop: _zyNav == 0,
                  ),
                ),
              ),
              if (_zyNav == 2) buildZyVipPage(context),
              // The settings are a page of the main window, not a second tab.
              if (_zyNav == 3)
                DesktopSettingPage(
                  key: const ValueKey('zy-settings'),
                  initialTabkey: _zySettingsTab,
                ),
            ],
          ),
        ),
      ],
    );
  }

  Widget buildZySidebar(BuildContext context) {
    return Container(
      width: 200,
      color: Theme.of(context).colorScheme.background,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(20, 16, 12, 4),
            child: Row(
              children: [
                loadIcon(28),
                const SizedBox(width: 10),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        bind.mainGetAppNameSync(),
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(
                            fontSize: 16, fontWeight: FontWeight.w700),
                      ),
                      Text(
                        'v$kZyVersion',
                        style: TextStyle(
                            fontSize: 11,
                            color: Theme.of(context)
                                .textTheme
                                .titleLarge
                                ?.color
                                ?.withOpacity(0.5)),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
          Center(child: buildPresetPasswordWarning()),
          const SizedBox(height: 8),
          _buildZyNavItem(
              context, 0, Icons.desktop_windows, translate('Remote Control')),
          _buildZyNavItem(context, 1, Icons.grid_view_rounded, translate('Device List')),
          _buildZyNavItem(context, 2, Icons.flash_on, translate('Membership')),
          _buildZyNavItem(context, 3, Icons.settings, translate('Settings')),
          Expanded(
            child: SingleChildScrollView(
              child: Obx(() => buildHelpCards(stateGlobal.updateUrl.value)),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildZyNavItem(
      BuildContext context, int index, IconData icon, String label) {
    final bool selected = _zyNav == index;
    final bool dark = Theme.of(context).brightness == Brightness.dark;
    final Color accent = dark ? const Color(0xFF4FD1C5) : MyTheme.accent;
    final Color? fg =
        selected ? accent : Theme.of(context).textTheme.titleLarge?.color;
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 2),
      child: InkWell(
        borderRadius: BorderRadius.circular(10),
        onTap: () {
          if (index == 3) {
            DesktopTabPage.onAddSetting();
            return;
          }
          setState(() {
            _zyNav = index;
          });
        },
        child: Container(
          height: 44,
          padding: const EdgeInsets.symmetric(horizontal: 12),
          decoration: BoxDecoration(
            color: selected ? accent.withOpacity(0.12) : null,
            borderRadius: BorderRadius.circular(10),
          ),
          child: Row(
            children: [
              Icon(icon, size: 18, color: fg),
              const SizedBox(width: 10),
              Expanded(
                child: Text(
                  label,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(
                      fontSize: 14,
                      color: fg,
                      fontWeight:
                          selected ? FontWeight.w600 : FontWeight.w500),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget buildZyThisPcCard(BuildContext context) {
    return ChangeNotifierProvider.value(
      value: gFFI.serverModel,
      child: Consumer<ServerModel>(
        builder: (context, model, child) {
          return _buildZyThisPcCard2(context, model);
        },
      ),
    );
  }

  Widget _buildZyThisPcCard2(BuildContext context, ServerModel model) {
    final Color? textColor = Theme.of(context).textTheme.titleLarge?.color;
    final labelStyle =
        TextStyle(fontSize: 13, color: textColor?.withOpacity(0.6));
    final bool showOneTime = model.approveMode != 'click' &&
        model.verificationMethod != kUsePermanentPassword;
    final String pwdText = model.serverPasswd.text;
    final bool hasPwd = showOneTime && pwdText.isNotEmpty && pwdText != '-';
    final List<String> idParts = model.serverId.text
        .split(' ')
        .where((e) => e.isNotEmpty)
        .toList(growable: false);
    final List<String> idTiles = idParts.isEmpty ? <String>['-'] : idParts;

    Widget iconButton(IconData icon, String tip, VoidCallback onTap) {
      return Tooltip(
        message: tip,
        child: InkWell(
          borderRadius: BorderRadius.circular(8),
          onTap: onTap,
          child: Container(
            width: 36,
            height: 36,
            decoration: BoxDecoration(
              border: Border.all(color: Theme.of(context).dividerColor),
              borderRadius: BorderRadius.circular(8),
            ),
            child: Icon(icon, size: 18, color: textColor?.withOpacity(0.7)),
          ),
        ),
      );
    }

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        borderRadius: const BorderRadius.all(Radius.circular(13)),
        border: Border.all(color: Theme.of(context).dividerColor),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisSize: MainAxisSize.min,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(
                  translate('This computer'),
                  style: const TextStyle(
                      fontSize: 16, fontWeight: FontWeight.w600),
                ),
              ),
              Obx(() {
                final bool stopped = svcStopped.value;
                final SvcStatus status = stateGlobal.svcStatus.value;
                final bool ready = status == SvcStatus.ready;
                final Color c = (!stopped && ready)
                    ? const Color(0xFF1E9E6A)
                    : Colors.grey;
                return Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Container(
                      width: 8,
                      height: 8,
                      decoration:
                          BoxDecoration(color: c, shape: BoxShape.circle),
                    ),
                    const SizedBox(width: 6),
                    Text(
                      translate(stopped
                          ? 'Paused'
                          : (ready
                              ? 'Online'
                              : (status == SvcStatus.connecting
                                  ? 'Getting ready'
                                  : 'Offline'))),
                      style: TextStyle(fontSize: 13, color: c),
                    ),
                  ],
                );
              }),
            ],
          ),
          const SizedBox(height: 10),
          Text(translate('Device code'), style: labelStyle),
          const SizedBox(height: 6),
          Row(
            children: [
              Flexible(
                child: FittedBox(
                  fit: BoxFit.scaleDown,
                  alignment: Alignment.centerLeft,
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      for (final part in idTiles)
                        Container(
                          margin: const EdgeInsets.only(right: 6),
                          padding: const EdgeInsets.symmetric(
                              horizontal: 10, vertical: 6),
                          decoration: BoxDecoration(
                            color: Theme.of(context).colorScheme.background,
                            borderRadius: BorderRadius.circular(8),
                          ),
                          child: Text(
                            part,
                            style: const TextStyle(
                                fontSize: 24,
                                fontWeight: FontWeight.w600,
                                letterSpacing: 1.5),
                          ),
                        ),
                    ],
                  ),
                ),
              ),
              const SizedBox(width: 4),
              iconButton(Icons.copy, translate('Copy'), () {
                Clipboard.setData(ClipboardData(text: model.serverId.text));
                showToast(translate('Copied'));
              }),
            ],
          ),
          const SizedBox(height: 10),
          Text(translate('One-time Password'), style: labelStyle),
          const SizedBox(height: 6),
          Row(
            children: [
              Expanded(
                child: Container(
                  height: 36,
                  alignment: Alignment.centerLeft,
                  padding: const EdgeInsets.symmetric(horizontal: 10),
                  decoration: BoxDecoration(
                    color: Theme.of(context).colorScheme.background,
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: Obx(() => Text(
                        (_zyShowPwd.value || !hasPwd)
                            ? pwdText
                            : '\u2022\u2022\u2022\u2022\u2022\u2022',
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(
                            fontSize: 16,
                            fontWeight: FontWeight.w600,
                            letterSpacing: 2),
                      )),
                ),
              ),
              if (hasPwd) const SizedBox(width: 6),
              if (hasPwd)
                Obx(() => iconButton(
                        _zyShowPwd.value
                            ? Icons.visibility_off
                            : Icons.visibility,
                        translate(_zyShowPwd.value ? 'Hide' : 'Show'), () {
                      _zyShowPwd.value = !_zyShowPwd.value;
                    })),
              if (showOneTime) const SizedBox(width: 6),
              if (showOneTime)
                iconButton(Icons.refresh, translate('Refresh Password'), () {
                  bind.mainUpdateTemporaryPassword();
                }),
              if (hasPwd) const SizedBox(width: 6),
              if (hasPwd)
                iconButton(Icons.copy, translate('Copy'), () {
                  Clipboard.setData(ClipboardData(text: pwdText));
                  showToast(translate('Copied'));
                }),
            ],
          ),
          const SizedBox(height: 10),
          Text(translate('Permanent password'), style: labelStyle),
          const SizedBox(height: 6),
          Row(
            children: [
              Expanded(
                child: Container(
                  height: 36,
                  alignment: Alignment.centerLeft,
                  padding: const EdgeInsets.symmetric(horizontal: 10),
                  decoration: BoxDecoration(
                    color: Theme.of(context).colorScheme.background,
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: Obx(() => Text(
                        translate(zyPermanentPasswordSet.value
                            ? 'Already set'
                            : 'Not set'),
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(
                            fontSize: 14,
                            color: zyPermanentPasswordSet.value
                                ? textColor
                                : textColor?.withOpacity(0.6)),
                      )),
                ),
              ),
              if (!bind.isDisableSettings() &&
                  !isChangePermanentPasswordDisabled())
                const SizedBox(width: 6),
              if (!bind.isDisableSettings() &&
                  !isChangePermanentPasswordDisabled())
                InkWell(
                  borderRadius: BorderRadius.circular(8),
                  onTap: () async {
                    // Set, change or remove it right here (no detour through
                    // the settings page).
                    await zySetPermanentPassword(() async {
                      // The password that was just set has to be accepted: if
                      // only one-time passwords were, accept both kinds.
                      if (model.verificationMethod == kUseTemporaryPassword) {
                        await model.setVerificationMethod(kUseBothPasswords);
                        await model.updatePasswordModel();
                      }
                    });
                  },
                  child: Container(
                    height: 36,
                    alignment: Alignment.center,
                    padding: const EdgeInsets.symmetric(horizontal: 14),
                    decoration: BoxDecoration(
                      border:
                          Border.all(color: Theme.of(context).dividerColor),
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: Obx(() => Text(
                          translate(
                              zyPermanentPasswordSet.value ? 'Modify' : 'Set'),
                          style: TextStyle(
                              fontSize: 13,
                              color: textColor?.withOpacity(0.85)),
                        )),
                  ),
                ),
            ],
          ),
          const SizedBox(height: 4),
          Row(
            children: [
              Expanded(
                child: Text(
                    translate('Allow others to control this computer'),
                    style: const TextStyle(fontSize: 13)),
              ),
              Obx(() => Switch(
                    value: !svcStopped.value,
                    onChanged: (bool v) async {
                      if (!v && !await zyConfirmWhileControlled()) {
                        return;
                      }
                      if (isWindows) {
                        // Wait for the option to be stored, so the switch
                        // follows at once instead of at the next refresh.
                        await mainSetBoolOption(kOptionStopService, !v);
                      } else {
                        await start_service(v);
                      }
                      final bool stopped =
                          await mainGetBoolOption(kOptionStopService);
                      if (stopped != svcStopped.value) {
                        svcStopped.value = stopped;
                      }
                    },
                  )),
            ],
          ),
        ],
      ),
    );
  }

  /// ZyDesk: tell the user once per start that a newer version is published.
  void _zyPromptUpdate(String url) {
    if (!mounted || _zyUpdatePrompted || url.isEmpty) {
      return;
    }
    if (!bind.mainIsInstalled()) {
      return;
    }
    // ZyDesk: with "Auto update" ticked the background service installs the new
    // version by itself; no prompt then.
    if (mainGetBoolOptionSync(kOptionAllowAutoUpdate)) {
      return;
    }
    _zyUpdatePrompted = true;
    zyShowUpdatePrompt(url);
  }

  /// ZyDesk: show the settings inside the main window (the last entry of the
  /// side bar). Everything that opens the settings ends up here, through
  /// DesktopTabPage.onAddSetting and DesktopHomePage.zyShowSettings.
  void _zyOpenSettings(SettingsTabKey page) {
    setState(() {
      if (_zyNav != 3) {
        _zySettingsTab = page;
      }
      _zyNav = 3;
    });
  }

  Widget buildZyVipPage(BuildContext context) {
    final Color? textColor = Theme.of(context).textTheme.titleLarge?.color;
    return Container(
      color: Theme.of(context).scaffoldBackgroundColor,
      alignment: Alignment.center,
      padding: const EdgeInsets.all(24),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          const Icon(Icons.flash_on, size: 48, color: MyTheme.accent),
          const SizedBox(height: 12),
          Text(
            translate('Membership'),
            style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w600),
          ),
          const SizedBox(height: 8),
          Text(
            translate(
                'Membership and the high-speed channel are under development.'),
            textAlign: TextAlign.center,
            style: TextStyle(fontSize: 14, color: textColor?.withOpacity(0.6)),
          ),
        ],
      ),
    );
  }
""")

# ---------------------------------------------------------------- 4. 连接页

patch(HOME, "主界面：设置显示在主窗口里（入口）", r"""class DesktopHomePage extends StatefulWidget {
  const DesktopHomePage({Key? key}) : super(key: key);

  @override
  State<DesktopHomePage> createState() => _DesktopHomePageState();
}
""", r"""class DesktopHomePage extends StatefulWidget {
  const DesktopHomePage({Key? key}) : super(key: key);

  @override
  State<DesktopHomePage> createState() => _DesktopHomePageState();

  /// ZyDesk: the settings are a page of the main window. Returns false when
  /// the home page cannot show them; then they open in a tab, as before.
  static bool zyShowSettings(SettingsTabKey page) {
    final state = _DesktopHomePageState._zyCurrent;
    if (state == null ||
        !state.mounted ||
        bind.isIncomingOnly() ||
        bind.isOutgoingOnly()) {
      return false;
    }
    state._zyOpenSettings(page);
    return true;
  }
}
""")

patch(HOME, "主界面：“发现新版本”提示（主界面和“关于”页共用）", r"""void setPasswordDialog({VoidCallback? notEmptyCallback}) async {
""", r"""/// ZyDesk: the "new version" prompt. The home page shows it once per start, and
/// "Check for updates" on the About page shows it on request. The tag makes sure
/// there is never more than one of them on screen.
void zyShowUpdatePrompt(String url) {
  if (url.isEmpty) {
    return;
  }
  const String tag = 'zy-update-prompt';
  final String newVersion = bind.mainGetNewVersion();
  // The offered version is the version of this window's own code: then the
  // other half of the program is older, because an earlier update could not
  // replace every file. Say that instead of "1.0.6 -> 1.0.6"; updating again
  // completes it.
  final bool repair = newVersion == kZyVersion;
  gFFI.dialogManager.dismissByTag(tag);
  gFFI.dialogManager.show((setState, close, context) {
    return CustomAlertDialog(
      title: Text(
        translate(repair ? 'Repair installation' : 'New version available'),
        style: const TextStyle(fontSize: 21),
      ),
      content: Text(repair
          ? translate(
              'The last update did not finish and some program files are still the old version. Update again to repair.')
          : '${translate('Current version')} $kZyVersion\n${translate('New version')} $newVersion'),
      actions: [
        dialogButton('Later', isOutline: true, onPressed: close),
        dialogButton('Update now', onPressed: () {
          close();
          handleUpdate(url);
        }),
      ],
      onCancel: close,
    );
  }, tag: tag);
}

void setPasswordDialog({VoidCallback? notEmptyCallback}) async {
""")

patch(TABPAGE, "设置显示在主窗口里，不再另开一个标签页", r"""  static void onAddSetting(
      {SettingsTabKey initialPage = SettingsTabKey.general}) {
    try {
""", r"""  static void onAddSetting(
      {SettingsTabKey initialPage = SettingsTabKey.general}) {
    // ZyDesk: the settings are a page of the main window, not a second tab.
    if (DesktopHomePage.zyShowSettings(initialPage)) {
      return;
    }
    try {
""")

patch(CONN, "连接页：可以放“这台电脑”卡片", r"""class ConnectionPage extends StatefulWidget {
  const ConnectionPage({Key? key}) : super(key: key);
""", r"""class ConnectionPage extends StatefulWidget {
  const ConnectionPage({Key? key, this.leading, this.showTop = true})
      : super(key: key);

  /// ZyDesk: card shown to the left of the connect box.
  final Widget? leading;

  /// ZyDesk: when false the top cards are hidden and the device list fills
  /// the page.
  final bool showTop;
""")

patch(CONN, "连接页：新增状态变量", r"""  final _menuOpen = false.obs;

  @override
  void initState() {
""", r"""  final _menuOpen = false.obs;

  // ZyDesk: 0 desktop, 1 file transfer, 2 terminal, 3 camera.
  int _zyMode = 0;

  @override
  void initState() {
""")

patch(CONN, "连接页：顶部两张卡片并排", r"""            Row(
              children: [
                Flexible(child: _buildRemoteIDTextField(context)),
              ],
            ).marginOnly(top: 22),
            SizedBox(height: 12),
            Divider().paddingOnly(right: 12),
            Expanded(child: PeerTabPage()),
""", r"""            Offstage(
              offstage: !widget.showTop,
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  if (widget.leading != null) Expanded(child: widget.leading!),
                  if (widget.leading != null) const SizedBox(width: 16),
                  if (widget.leading != null)
                    Expanded(child: _buildRemoteIDTextField(context))
                  else
                    Flexible(child: _buildRemoteIDTextField(context)),
                ],
              ).marginOnly(top: 22, right: 12),
            ),
            SizedBox(height: 12),
            Offstage(
              offstage: !widget.showTop,
              child: Divider().paddingOnly(right: 12),
            ),
            Expanded(child: PeerTabPage()),
""")

patch(CONN, "连接页：选择连上之后做什么", r"""  /// UI for the remote ID TextField.
  /// Search for a peer.
  Widget _buildRemoteIDTextField(BuildContext context) {
    var w = Container(
      width: 320 + 20 * 2,
      padding: const EdgeInsets.fromLTRB(20, 24, 20, 22),
      decoration: BoxDecoration(
          borderRadius: const BorderRadius.all(Radius.circular(13)),
          border: Border.all(color: Theme.of(context).colorScheme.background)),
      child: Ink(
        child: Column(
          children: [
            getConnectionPageTitle(context, false).marginOnly(bottom: 15),
""", r"""  /// ZyDesk: connect with the action picked in the chips.
  void _zyConnect() {
    onConnect(
        isFileTransfer: _zyMode == 1,
        isTerminal: _zyMode == 2,
        isViewCamera: _zyMode == 3);
  }

  Widget _buildZyModeChip(
      BuildContext context, int index, IconData icon, String label) {
    final bool selected = _zyMode == index;
    final bool dark = Theme.of(context).brightness == Brightness.dark;
    final Color accent = dark ? const Color(0xFF4FD1C5) : MyTheme.accent;
    final Color? fg =
        selected ? accent : Theme.of(context).textTheme.titleLarge?.color;
    return InkWell(
      borderRadius: BorderRadius.circular(8),
      onTap: () {
        setState(() {
          _zyMode = index;
        });
      },
      child: Container(
        height: 36,
        padding: const EdgeInsets.symmetric(horizontal: 10),
        decoration: BoxDecoration(
          color: selected ? accent.withOpacity(0.12) : null,
          border: Border.all(
              color: selected ? accent : Theme.of(context).dividerColor),
          borderRadius: BorderRadius.circular(8),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(icon, size: 16, color: fg),
            const SizedBox(width: 6),
            Flexible(
              child: Text(
                label,
                overflow: TextOverflow.ellipsis,
                style: TextStyle(
                    fontSize: 13,
                    color: fg,
                    fontWeight:
                        selected ? FontWeight.w600 : FontWeight.normal),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildZyModes(BuildContext context) {
    return Align(
      alignment: Alignment.centerLeft,
      child: Wrap(
        spacing: 8,
        runSpacing: 8,
        children: [
          _buildZyModeChip(
              context, 0, Icons.desktop_windows, translate('Control desktop')),
          _buildZyModeChip(
              context, 1, Icons.folder, translate('Transfer file')),
          if (!isTerminalMenuHidden())
            _buildZyModeChip(
                context, 2, Icons.terminal, translate('Terminal')),
          if (!isViewCameraMenuHidden())
            _buildZyModeChip(
                context, 3, Icons.videocam_outlined, translate('View camera')),
        ],
      ),
    );
  }

  /// UI for the remote ID TextField.
  /// Search for a peer.
  Widget _buildRemoteIDTextField(BuildContext context) {
    var w = Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
          borderRadius: const BorderRadius.all(Radius.circular(13)),
          border: Border.all(color: Theme.of(context).dividerColor)),
      child: Ink(
        child: Column(
          children: [
            Align(
              alignment: Alignment.centerLeft,
              child: Text(
                translate('Control another computer'),
                style:
                    const TextStyle(fontSize: 16, fontWeight: FontWeight.w600),
              ),
            ).marginOnly(bottom: 10),
""")

patch(CONN, "连接页：按回车也按选中的方式连接", r"""                          onSubmitted: (_) {
                            onConnect();
                          },
""", r"""                          onSubmitted: (_) {
                            _zyConnect();
                          },
""")

patch(CONN, "连接页：大号“开始远程”按钮", r"""            Padding(
              padding: const EdgeInsets.only(top: 13.0),
              child: Row(mainAxisAlignment: MainAxisAlignment.end, children: [
                SizedBox(
                  height: 28.0,
                  child: ElevatedButton(
                    onPressed: () {
                      onConnect();
                    },
                    child: Text(translate("Connect")),
                  ),
                ),
                const SizedBox(width: 8),
                Container(
                  height: 28.0,
                  width: 28.0,
""", r"""            _buildZyModes(context).marginOnly(top: 10),
            Padding(
              padding: const EdgeInsets.only(top: 10.0),
              child: Row(mainAxisAlignment: MainAxisAlignment.end, children: [
                Expanded(
                  child: SizedBox(
                    height: 40.0,
                    child: ElevatedButton(
                      onPressed: () {
                        _zyConnect();
                      },
                      child: Text(translate("Connect")),
                    ),
                  ),
                ),
                const SizedBox(width: 8),
                Container(
                  height: 40.0,
                  width: 40.0,
""")

# ---------------------------------------------------------------- 5. 设备卡片：改名字

patch(CARD, "设备卡片：接收“改名字”回调", r"""  final PopupMenuEntryBuilder popupMenuEntryBuilder;

  const _PeerCard(
      {required this.peer,
      required this.tab,
      required this.connect,
      required this.popupMenuEntryBuilder,
      Key? key})
      : super(key: key);
""", r"""  final PopupMenuEntryBuilder popupMenuEntryBuilder;

  /// ZyDesk: shows a pencil on the card when set.
  final VoidCallback? onRename;

  const _PeerCard(
      {required this.peer,
      required this.tab,
      required this.connect,
      required this.popupMenuEntryBuilder,
      this.onRename,
      Key? key})
      : super(key: key);
""")

patch(CARD, "设备卡片：铅笔按钮", r"""  bool _showNote(Peer peer) {
    return peerTabShowNote(widget.tab) && peer.note.isNotEmpty;
  }
""", r"""  bool _showNote(Peer peer) {
    return peerTabShowNote(widget.tab) && peer.note.isNotEmpty;
  }

  /// ZyDesk: small pencil to give the device a custom name.
  Widget _buildZyRenameButton() {
    return Tooltip(
      message: translate('Rename'),
      child: InkWell(
        borderRadius: BorderRadius.circular(6),
        onTap: widget.onRename,
        child: const Padding(
          padding: EdgeInsets.all(4),
          child: Icon(Icons.edit, size: 14, color: Colors.grey),
        ),
      ),
    );
  }
""")

patch(CARD, "设备卡片（列表样式）：放上铅笔", r"""                isPortrait
                    ? checkBoxOrActionMorePortrait(peer)
                    : checkBoxOrActionMoreLandscape(peer, isTile: true),
""", r"""                if (!isPortrait && widget.onRename != null)
                  _buildZyRenameButton(),
                isPortrait
                    ? checkBoxOrActionMorePortrait(peer)
                    : checkBoxOrActionMoreLandscape(peer, isTile: true),
""")

patch(CARD, "设备卡片（方块样式）：放上铅笔", r"""                      ]).paddingSymmetric(vertical: 8)),
                      checkBoxOrActionMoreLandscape(peer, isTile: false),
""", r"""                      ]).paddingSymmetric(vertical: 8)),
                      if (widget.onRename != null) _buildZyRenameButton(),
                      checkBoxOrActionMoreLandscape(peer, isTile: false),
""")

patch(CARD, "设备卡片：把“改名字”接上", r"""      connect: (BuildContext context, String id) =>
          connectInPeerTab(context, peer, tab),
      popupMenuEntryBuilder: _buildPopupMenuEntry,
    );
  }
""", r"""      connect: (BuildContext context, String id) =>
          connectInPeerTab(context, peer, tab),
      popupMenuEntryBuilder: _buildPopupMenuEntry,
      onRename: (tab == PeerTabIndex.recent || tab == PeerTabIndex.fav)
          ? () => _zyRenamePeer(peer.id)
          : null,
    );
  }

  /// ZyDesk: same as the "Rename" menu entry, reachable from the pencil.
  void _zyRenamePeer(String id) async {
    String oldName = await _getAlias(id);
    renameDialog(
        oldName: oldName,
        onSubmit: (String newName) async {
          if (newName != oldName) {
            await bind.mainSetPeerAlias(id: id, alias: newName);
            showToast(translate('Successful'));
            _update();
          }
        });
  }
""")

# ---------------------------------------------------------------- 6. “关于”页

patch(SETTING, "关于页：重做（检查更新、开源软件声明、技术信息）", r"""class _AboutState extends State<_About> {
  @override
  Widget build(BuildContext context) {
    return futureBuilder(future: () async {
      final license = await bind.mainGetLicense();
      final version = await bind.mainGetVersion();
      final buildDate = await bind.mainGetBuildDate();
      final fingerprint = await bind.mainGetFingerprint();
      final myId = await bind.mainGetMyId();
      return {
        'license': license,
        'version': version,
        'buildDate': buildDate,
        'fingerprint': fingerprint,
        'myId': myId
      };
    }(), hasData: (data) {
      final license = data['license'].toString();
      final version = data['version'].toString();
      final buildDate = data['buildDate'].toString();
      final fingerprint = data['fingerprint'].toString();
      final myId = data['myId'].toString();
      const linkStyle = TextStyle(decoration: TextDecoration.underline);
      final scrollController = ScrollController();
      return SingleChildScrollView(
        controller: scrollController,
        child: _Card(title: translate('About RustDesk'), children: [
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const SizedBox(
                height: 8.0,
              ),
              SelectionArea(
                  child: Text('${translate('Version')}: $version')
                      .marginSymmetric(vertical: 4.0)),
              SelectionArea(
                  child: Text('${translate('Build Date')}: $buildDate')
                      .marginSymmetric(vertical: 4.0)),
              if (!isWeb)
                SelectionArea(
                    child: Text('${translate('Fingerprint')}: $fingerprint')
                        .marginSymmetric(vertical: 4.0)),
              SelectionArea(
                  child: Text('${translate('ID')}: $myId')
                      .marginSymmetric(vertical: 4.0)),
              InkWell(
                  onTap: () {
                    launchUrlString('https://rustdesk.com/privacy.html');
                  },
                  child: Text(
                    translate('Privacy Statement'),
                    style: linkStyle,
                  ).marginSymmetric(vertical: 4.0)),
              InkWell(
                  onTap: () {
                    launchUrlString('https://rustdesk.com');
                  },
                  child: Text(
                    translate('Website'),
                    style: linkStyle,
                  ).marginSymmetric(vertical: 4.0)),
              Container(
                decoration: const BoxDecoration(color: Color(0xFF2c8cff)),
                padding:
                    const EdgeInsets.symmetric(vertical: 24, horizontal: 8),
                child: SelectionArea(
                    child: Row(
                  children: [
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Copyright © ${DateTime.now().toString().substring(0, 4)} Purslane Tech Pte. Ltd.\n$license',
                            style: const TextStyle(color: Colors.white),
                          ),
                          Text(
                            translate('Slogan_tip'),
                            style: TextStyle(
                                fontWeight: FontWeight.w800,
                                color: Colors.white),
                          )
                        ],
                      ),
                    ),
                  ],
                )),
              ).marginSymmetric(vertical: 4.0)
            ],
          ).marginOnly(left: _kContentHMargin)
        ]),
      );
    });
  }
}

""", r"""class _AboutState extends State<_About> {
  // ZyDesk: what "Check for updates" last reported: '' (nothing yet),
  // 'checking', 'latest', 'error', 'portable' or 'off'.
  static const _zyCheckedEvent = 'zy_update_checked';
  final RxString _zyCheck = ''.obs;
  Timer? _zyCheckTimer;

  @override
  void initState() {
    super.initState();
    platformFFI.registerEventHandler(_zyCheckedEvent, _zyCheckedEvent,
        (Map<String, dynamic> evt) async {
      _zyCheckTimer?.cancel();
      final status = evt['status'];
      final url = evt['url'];
      if (status == 'new' && url is String && url.isNotEmpty) {
        _zyCheck.value = '';
        zyShowUpdatePrompt(url);
      } else if (status is String && status != 'new') {
        _zyCheck.value = status;
      } else {
        _zyCheck.value = 'error';
      }
    }, replace: true);
  }

  @override
  void dispose() {
    _zyCheckTimer?.cancel();
    platformFFI.unregisterEventHandler(_zyCheckedEvent, _zyCheckedEvent);
    super.dispose();
  }

  /// "Check for updates": the answer comes back as a 'zy_update_checked' event.
  void _zyCheckUpdate() {
    if (_zyCheck.value == 'checking') {
      return;
    }
    _zyCheck.value = 'checking';
    _zyCheckTimer?.cancel();
    _zyCheckTimer = Timer(const Duration(seconds: 40), () {
      if (_zyCheck.value == 'checking') {
        _zyCheck.value = 'error';
      }
    });
    bind.mainSetCommon(key: 'zy-check-update', value: '');
  }

  String _zyCheckText(String status) {
    switch (status) {
      case 'checking':
        return translate('Checking for updates...');
      case 'latest':
        return translate('You are using the latest version.');
      case 'error':
        return translate(
            'Could not check for updates. Please check your network and try again.');
      case 'portable':
        return translate(
            'Online update is available in the installed version only.');
      case 'off':
        return translate('Online update is not enabled in this build.');
      default:
        return '';
    }
  }

  /// The notices the licence asks for, one click away.
  void _zyShowLicenses(String coreVersion, String buildDate) {
    const sourceUrl = '__ZY_SOURCE_URL__';
    const licenseUrl = 'https://www.gnu.org/licenses/agpl-3.0.html';
    msgBoxCommon(
        gFFI.dialogManager,
        'Open-source notices',
        SelectionArea(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                  '$appName ${translate('is based on the open-source software')} RustDesk $coreVersion ${translate('with modifications.')}'),
              const SizedBox(height: 4),
              Text('${translate('Modified version, built on')} $buildDate'),
              const SizedBox(height: 8),
              Text(
                  'RustDesk: Copyright \u00A9 ${DateTime.now().toString().substring(0, 4)} Purslane Tech Pte. Ltd.'),
              const SizedBox(height: 8),
              Text(translate(
                  'This software is released under the GNU AGPL-3.0 license, with no warranty. You may redistribute it under the terms of that license.')),
              const SizedBox(height: 8),
              Text('${translate('Source code')}: $sourceUrl'),
            ],
          ),
        ),
        [
          dialogButton('License text', isOutline: true, onPressed: () {
            launchUrlString(licenseUrl);
          }),
          dialogButton('Source code', isOutline: true, onPressed: () {
            launchUrlString(sourceUrl);
          }),
          dialogButton('Close', onPressed: () {
            gFFI.dialogManager.dismissAll();
          }),
        ]);
  }

  /// Details that only matter when something has to be looked into.
  void _zyShowTechInfo(
      String buildDate, String fingerprint, String myId, String license) {
    msgBoxCommon(
        gFFI.dialogManager,
        'Technical information',
        SelectionArea(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('${translate('Version')}: $kZyVersion'),
              const SizedBox(height: 6),
              Text('${translate('Build Date')}: $buildDate'),
              const SizedBox(height: 6),
              Text('${translate('ID')}: $myId'),
              const SizedBox(height: 6),
              Text('${translate('Fingerprint')}: $fingerprint'),
              if (license.isNotEmpty) const SizedBox(height: 6),
              if (license.isNotEmpty) Text(license),
            ],
          ),
        ),
        [
          dialogButton('Close', onPressed: () {
            gFFI.dialogManager.dismissAll();
          }),
        ]);
  }

  Widget _zyLink(BuildContext context, String label, VoidCallback onTap) {
    return InkWell(
      borderRadius: BorderRadius.circular(4),
      onTap: onTap,
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 4),
        child: Text(
          translate(label),
          style: TextStyle(fontSize: 13, color: MyTheme.zyAccent(context)),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return futureBuilder(future: () async {
      final license = await bind.mainGetLicense();
      final version = await bind.mainGetVersion();
      final buildDate = await bind.mainGetBuildDate();
      final fingerprint = await bind.mainGetFingerprint();
      final myId = await bind.mainGetMyId();
      return {
        'license': license,
        'version': version,
        'buildDate': buildDate,
        'fingerprint': fingerprint,
        'myId': myId
      };
    }(), hasData: (data) {
      final license = data['license'].toString();
      final version = data['version'].toString();
      final buildDate = data['buildDate'].toString();
      final fingerprint = data['fingerprint'].toString();
      final myId = data['myId'].toString();
      final Color? zyText = Theme.of(context).textTheme.titleLarge?.color;
      final TextStyle zySmall =
          TextStyle(fontSize: 13, color: zyText?.withOpacity(0.6));
      final scrollController = ScrollController();
      return SingleChildScrollView(
        controller: scrollController,
        child: _Card(title: translate('About RustDesk'), children: [
          // ZyDesk: logo, name, version and "Check for updates" in the middle;
          // everything else is one click away at the bottom.
          SizedBox(
            width: double.infinity,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.center,
              children: [
                const SizedBox(height: 12),
                loadIcon(64),
                const SizedBox(height: 10),
                Text(appName,
                    style: const TextStyle(
                        fontSize: 22, fontWeight: FontWeight.w700)),
                const SizedBox(height: 4),
                SelectionArea(
                    child: Text('${translate('Version')} $kZyVersion',
                        style: zySmall)),
                const SizedBox(height: 16),
                Obx(() => SizedBox(
                      height: 36,
                      child: ElevatedButton(
                        onPressed: _zyCheck.value == 'checking'
                            ? null
                            : _zyCheckUpdate,
                        child: Text(translate('Check for updates')),
                      ),
                    )),
                const SizedBox(height: 8),
                Obx(() => SizedBox(
                      height: 20,
                      child: Text(
                        _zyCheckText(_zyCheck.value),
                        textAlign: TextAlign.center,
                        overflow: TextOverflow.ellipsis,
                        style: zySmall,
                      ),
                    )),
                const SizedBox(height: 12),
                const Divider(height: 1),
                const SizedBox(height: 6),
                Wrap(
                  alignment: WrapAlignment.center,
                  crossAxisAlignment: WrapCrossAlignment.center,
                  children: [
                    if (_kZyAboutOssLink)
                      _zyLink(context, 'Open-source notices', () {
                        _zyShowLicenses(version, buildDate);
                      }),
                    _zyLink(context, 'Technical information', () {
                      _zyShowTechInfo(buildDate, fingerprint, myId, license);
                    }),
                  ],
                ),
              ],
            ),
          ).marginOnly(left: _kContentHMargin)
        ]),
      );
    });
  }
}

""")

patch(SETTING, "设置页：左边的分类窄一些；“开源软件声明”入口显不显示", r"""const double _kTabWidth = 200;
""", r"""// ZyDesk: the settings sit next to the main window's side bar now.
const double _kTabWidth = 160;
// ZyDesk: whether the About page links to the open-source notices
// (set at build time).
const bool _kZyAboutOssLink = __ZY_ABOUT_OSS__;
// ZyDesk: the address of the official website; empty when there is none yet
// (set at build time).
const String _kZyWebsite = '__ZY_WEBSITE__';
""")

patch(SETTING, "设置页：左边的分类和右边的内容用同一种底色（主窗口里只有一条侧栏）", r"""    return Scaffold(
      backgroundColor: Theme.of(context).colorScheme.background,
      body: _buildBlock(
        children: <Widget>[
          SizedBox(
            width: _kTabWidth,
""", r"""    return Scaffold(
      // ZyDesk: the settings are shown next to the main window's side bar; their
      // own list of categories takes the colour of the page, not of a second side bar.
      backgroundColor: Theme.of(context).scaffoldBackgroundColor,
      body: _buildBlock(
        children: <Widget>[
          SizedBox(
            width: _kTabWidth,
""")

patch(SETTING, "设置页：可以开关“启动时检查软件更新”", r"""      if (!isWeb && !bind.isCustomClient())
        _OptionCheckBox(
          context,
          'Check for software update on startup',
""", r"""      if (!isWeb)
        _OptionCheckBox(
          context,
          'Check for software update on startup',
""")

patch(SETTING, "设置页：“自动更新”选项只在已安装的 Windows 版里提供（和官方一样）", r"""    final showAutoUpdate = (isWindows && bind.mainIsInstalled()) ||
    (isMacOS && bind.mainIsInstalled() && bind.mainIsInstalledDaemon(prompt: false) && !bind.isCustomClient());
""", r"""    // ZyDesk: offered in the installed Windows program, as in the original. When it
    // is ticked, the background service installs new versions by itself.
    final showAutoUpdate = isWindows && bind.mainIsInstalled();
""")

patch(SETTING, "设置 -> 安全：打开就能改，不用先“解锁”（设了 PIN 码的除外）", r"""  bool locked = bind.mainIsInstalled();
""", r"""  // ZyDesk: no "unlock" step with an administrator prompt. The page is locked
  // only when the user protects the settings with an unlock PIN.
  bool locked = zySettingsLockedByPin();
""")

patch(SETTING, "设置 -> 网络：打开就能改，不用先“解锁”（设了 PIN 码的除外）", r"""  bool locked = !isWeb && bind.mainIsInstalled();
""", r"""  // ZyDesk: as on the Security page.
  bool locked = !isWeb && zySettingsLockedByPin();
""")

patch(SETTING, "主界面上设置安全密码用的入口（设了 PIN 码时先问 PIN 码）", r"""Widget _lock(
  bool locked,
  String label,
  Function() onUnlock,
) {
""", r"""/// ZyDesk: set, change or remove the permanent password from the home page. As on
/// the settings pages, the unlock PIN is asked for first when one is set.
Future<void> zySetPermanentPassword(VoidCallback? notEmptyCallback) async {
  if (zySettingsLockedByPin()) {
    checkUnlockPinDialog(bind.mainGetUnlockPin(), () {
      setPasswordDialog(notEmptyCallback: notEmptyCallback);
    });
  } else {
    setPasswordDialog(notEmptyCallback: notEmptyCallback);
  }
}

Widget _lock(
  bool locked,
  String label,
  Function() onUnlock,
) {
""")

# ---------------------------------------------------------------- 7. 检查新版本（界面部分）

patch(COMMON, "改了名字的版本也检查新版本", r"""void checkUpdate() {
  if (!isWeb) {
    if (!bind.isCustomClient()) {
      platformFFI.registerEventHandler(
""", r"""/// ZyDesk: our own version number, baked in at build time.
const String kZyVersion = '__ZY_VERSION__';

/// ZyDesk: true when this build does not offer what its server cannot do
/// (a built-in switch, turned on in common.rs).
bool get zyHideUnsupported =>
    bind.mainGetBuildinOption(key: 'zy-hide-unsupported') == 'Y';

/// ZyDesk: the settings can be changed without asking for anything first,
/// unless the user has chosen to protect them with an unlock PIN (then the
/// PIN is asked). As in the official code, the PIN exists only in the
/// installed program.
bool zySettingsLockedByPin() =>
    bind.mainIsInstalled() &&
    !isUnlockPinDisabled() &&
    bind.mainGetUnlockPin().isNotEmpty;

/// ZyDesk: whether a permanent password is set. The home page shows it.
final RxBool zyPermanentPasswordSet = false.obs;

/// ZyDesk: ask the background service whether a permanent password is set.
Future<void> zyRefreshPermanentPasswordSet() async {
  try {
    final bool isSet =
        (await bind.mainGetCommon(key: 'permanent-password-set')) == 'true';
    if (zyPermanentPasswordSet.value != isSet) {
      zyPermanentPasswordSet.value = isSet;
    }
  } catch (e) {
    debugPrint('zyRefreshPermanentPasswordSet: $e');
  }
}

void checkUpdate() {
  if (!isWeb) {
    // ZyDesk: renamed builds check too (against our own update server).
    if (!isWeb) {
      platformFFI.registerEventHandler(
""")

# ---------------------------------------------------------------- 8. 开关不再重开窗口（Rust）

patch(RS_UI, "开关：服务在运行时只暂停/恢复，不卸载服务", r"""        #[cfg(any(target_os = "windows", target_os = "linux"))]
        {
            if crate::platform::is_installed() {
                if value == "Y" {
                    if crate::platform::uninstall_service(true, false) {
                        return;
                    }
                } else {
                    if crate::platform::install_service() {
                        return;
                    }
                }
                return;
            }
        }
""", r"""        #[cfg(any(target_os = "windows", target_os = "linux"))]
        {
            // ZyDesk: pausing and resuming only flip the option below (no service
            // removal, no UAC prompt, no window restart). The background service is
            // (re)installed only when it is missing and remote control is switched on.
            #[cfg(target_os = "windows")]
            let zy_soft = value == "Y" || crate::platform::is_self_service_running();
            #[cfg(not(target_os = "windows"))]
            let zy_soft = false;
            if crate::platform::is_installed() && !zy_soft {
                if value == "Y" {
                    if crate::platform::uninstall_service(true, false) {
                        return;
                    }
                } else {
                    if crate::platform::install_service() {
                        return;
                    }
                }
                return;
            }
        }
""")

patch(RS_UI, "开关：自己动过开关，就不再按“退出前的状态”自动恢复", r"""        let mut options = OPTIONS.lock().unwrap();
        if value.is_empty() {
            options.remove(&key);
        } else {
            options.insert(key.clone(), value.clone());
        }
        ipc::set_options(options.clone()).ok();
""", r"""        let mut options = OPTIONS.lock().unwrap();
        if value.is_empty() {
            options.remove(&key);
        } else {
            options.insert(key.clone(), value.clone());
        }
        // ZyDesk: the switch is the user's own choice. It replaces the note that
        // "Quit" in the tray menu leaves for the next start.
        if key == "stop-service" {
            options.remove("zy-resume-on-start");
        }
        ipc::set_options(options.clone()).ok();
""")

# ---------------------------------------------------------------- 8b. 右下角图标常驻、“退出”才真正退出（版本 4）
#
# 官方的设计：右下角图标只在“后台服务装着”的时候才有；菜单里的“停止服务”会把服务整个卸掉。
# 官方的安装/升级代码还把“已暂停”当成“不要后台服务”：这时安装或升级，会把服务和图标都去掉，
# 结果就是右下角没有图标、关掉窗口等于全部退出。
# 这里改成：服务和图标总是在；暂停只是暂停；菜单里的“退出”不卸载任何东西。

patch(RS_TRAY, "右下角菜单：打开主界面 / 退出", r"""    let hide_stop_service = crate::ui_interface::get_builtin_option(
        keys::OPTION_HIDE_STOP_SERVICE,
    ) == "Y";
    // The tray icon is only shown when the service is running, so we don't need to check
    // the `stop-service` option here.
    let quit_i = if !hide_stop_service {
        Some(MenuItem::new(translate("Stop service".to_owned()), true, None))
    } else {
        None
    };
    let open_i = MenuItem::new(translate("Open".to_owned()), true, None);
""", r"""    // ZyDesk: the menu is "Open main window" and "Quit". Quit does not remove the
    // background service (that needs administrator rights and restarts everything):
    // it pauses being controlled, closes the windows and takes this icon away until
    // the program is started again.
    let hide_stop_service = false;
    let quit_i = if !hide_stop_service {
        Some(MenuItem::new(translate("Quit".to_owned()), true, None))
    } else {
        None
    };
    let open_i = MenuItem::new(translate("Open main window".to_owned()), true, None);
""")

patch(RS_TRAY, "右下角图标：启动时把上次“退出”留下的暂停恢复过来", r"""    #[cfg(windows)]
    if !crate::platform::windows::try_lock_tray_single_instance() {
        log::info!("Another tray process is already running in this session, exit");
        return Ok(());
    }
""", r"""    #[cfg(windows)]
    if !crate::platform::windows::try_lock_tray_single_instance() {
        log::info!("Another tray process is already running in this session, exit");
        return Ok(());
    }
    // ZyDesk: starting the program again after "Quit" switches things back on.
    #[cfg(windows)]
    std::thread::spawn(zy_resume_after_quit);
""")

patch(RS_TRAY, "右下角菜单：“退出”不再卸载后台服务", r"""                    // Remove the icon first: on success `uninstall_service()` ends
                    // this process with `std::process::exit`, which skips the
                    // destructor that would remove it, leaving a ghost icon behind.
                    #[cfg(windows)]
                    let _ = _tray_icon
                        .lock()
                        .unwrap()
                        .as_mut()
                        .map(|t| t.set_visible(false));
                    if !crate::platform::uninstall_service(false, false) {
                        *control_flow = ControlFlow::Exit;
                    }
                    // Still alive, so stopping the service failed or was cancelled
                    // in the UAC prompt. Show the icon again.
                    #[cfg(windows)]
                    let _ = _tray_icon
                        .lock()
                        .unwrap()
                        .as_mut()
                        .map(|t| t.set_visible(true));
""", r"""                    // ZyDesk: "Quit" (carried out at the end of this function). While
                    // someone is connected, say what happens and ask first. The question
                    // has a thread of its own: a dialog inside the event loop blocks it.
                    #[cfg(windows)]
                    if zy_sessions == 0 {
                        zy_quit_sender.send(true).ok();
                    } else if !zy_asking {
                        zy_asking = true;
                        let sender = zy_quit_sender.clone();
                        std::thread::spawn(move || {
                            sender
                                .send(crate::platform::windows::zy_confirm_quit())
                                .ok();
                        });
                    }
                    #[cfg(not(windows))]
                    if !crate::platform::uninstall_service(false, false) {
                        *control_flow = ControlFlow::Exit;
                    }
""")

patch(RS_TRAY, "右下角图标：退出/恢复用到的几个函数", r"""fn load_icon_from_asset() -> Option<image::DynamicImage> {
""", r"""/// ZyDesk: "Quit" pauses being controlled through the background service and leaves
/// a mark next to the pause; the next start of this program (by hand, or when
/// logging in) takes the mark and that pause away again. A pause chosen with the
/// switch in the main window carries no mark and is left alone.
///
/// The options are read from the service and written back on the same connection,
/// so nothing else is changed, and nothing at all when the service cannot be reached.
/// Returns `None` when it could not be done.
#[cfg(windows)]
#[tokio::main(flavor = "current_thread")]
async fn zy_pause_or_resume(quit: bool) -> Option<()> {
    const PAUSED: &str = "stop-service";
    const MARK: &str = "zy-resume-on-start";
    let mut c = crate::ipc::connect(1000, "").await.ok()?;
    c.send(&Data::Options(None)).await.ok()?;
    let mut options = match c.next_timeout(2000).await {
        Ok(Some(Data::Options(Some(options)))) => options,
        _ => return None,
    };
    let paused = options.get(PAUSED).map_or(false, |v| v == "Y");
    let marked = options.get(MARK).map_or(false, |v| v == "Y");
    let changed = if quit {
        if paused {
            // Already paused, by the switch or by an earlier "Quit": leave it as it is.
            false
        } else {
            options.insert(PAUSED.to_owned(), "Y".to_owned());
            options.insert(MARK.to_owned(), "Y".to_owned());
            true
        }
    } else if marked {
        options.remove(PAUSED);
        options.remove(MARK);
        true
    } else {
        false
    };
    if changed {
        c.send(&Data::Options(Some(options))).await.ok()?;
        // The service answers once the change is applied.
        match c.next_timeout(3000).await {
            Ok(Some(Data::Options(None))) => {}
            _ => return None,
        }
    }
    Some(())
}

/// ZyDesk: "Quit" in the tray menu.
#[cfg(windows)]
fn zy_quit() {
    for _ in 0..3 {
        if zy_pause_or_resume(true).is_some() {
            break;
        }
        std::thread::sleep(Duration::from_millis(300));
    }
    crate::platform::zy_close_main_windows();
}

/// ZyDesk: undo the pause that "Quit" left behind. Called when the tray icon starts
/// and when the main window of the installed program starts. The background service
/// may still be starting right after logging in, so keep trying for a minute.
#[cfg(windows)]
pub(crate) fn zy_resume_after_quit() {
    for _ in 0..30 {
        if zy_pause_or_resume(false).is_some() {
            break;
        }
        std::thread::sleep(Duration::from_secs(2));
    }
    // A window that was starting at the same moment can write back the options it
    // had read before. Look once more when it has caught up.
    std::thread::sleep(Duration::from_secs(5));
    let _ = zy_pause_or_resume(false);
}

fn load_icon_from_asset() -> Option<image::DynamicImage> {
""")

patch(RS_MAIN, "打开主界面时总是把右下角图标带起来（已安装的那一份）", r"""        #[cfg(target_os = "windows")]
        let should_check_start_tray = crate::platform::is_self_service_running()
            && crate::platform::is_cur_exe_the_installed();
""", r"""        // ZyDesk: the installed copy always has its icon next to the clock, also
        // while the background service is not running.
        #[cfg(target_os = "windows")]
        let should_check_start_tray = crate::platform::is_cur_exe_the_installed();
        // ZyDesk: opening the program again after "Quit" switches things back on,
        // even if the tray icon cannot be started for some reason.
        #[cfg(target_os = "windows")]
        if should_check_start_tray {
            std::thread::spawn(crate::tray::zy_resume_after_quit);
        }
""")

patch(RS_WIN, "安装/升级时总是建好后台服务（“已暂停”不再等于“不要服务”）", r"""    let stop = Config::get_option("stop-service") == "Y";
    if stop {
        format!("
if exist \"%PROGRAMDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\Startup\\{app_name} Tray.lnk\" del""", r"""    // ZyDesk: "paused" is only a switch now. The background service and the tray
    // icon's start-up shortcut are always set up.
    let stop = false;
    if stop {
        format!("
if exist \"%PROGRAMDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\Startup\\{app_name} Tray.lnk\" del""")

patch(RS_WIN, "暂停时安装，后台服务也按平常的方式建好", r"""    if legacy.is_empty() || (is_create && Config::get_option("stop-service") == "Y") {
        return Ok(legacy);
    }
""", r"""    // ZyDesk: "paused" no longer means "no background service" (see
    // `get_create_service`), so it does not pick a different way to create it.
    if legacy.is_empty() {
        return Ok(legacy);
    }
""")

patch(RS_WIN, "安装后总是启动右下角图标", r"""    if Config::get_option("stop-service") != "Y" {
        allow_err!(std::process::Command::new(&exe).arg("--tray").spawn());
    }
    std::thread::sleep(std::time::Duration::from_millis(300));
""", r"""    // ZyDesk: the tray icon is always there; "paused" no longer takes it away.
    // The setup helper runs with administrator rights, so it leaves the icon to the
    // setup window, which starts it with the ordinary rights of the logged-in user.
    if zy_helper_request().is_none() {
        allow_err!(std::process::Command::new(&exe).arg("--tray").spawn());
    }
    std::thread::sleep(std::time::Duration::from_millis(300));
""")

patch(RS_WIN, "升级后总是有后台服务", r"""    let restore_service_cmd = if is_service_running {
        format!("sc start {}", &app_name)
    } else {
        "".to_owned()
    };
""", r"""    // ZyDesk: after an update the background service always exists and runs,
    // whether or not it did before. `sc create` only reports an error when the
    // service is already there; `sc start` then starts it.
    let _ = is_service_running;
    let restore_service_cmd = get_create_service(&exe);
""")

patch(RS_WIN, "升级后总是有右下角图标", r"""            if tray_sessions.is_empty() {
                log::info!("No tray process found.");
            } else {
""", r"""            if tray_sessions.is_empty() {
                log::info!("No tray process found.");
                // ZyDesk: the tray icon is always there after an update, also when
                // it was missing before.
                if !is_root {
                    allow_err!(run_exe_direct(&exe, vec!["--tray"], false));
                }
            } else {
""")

patch(RS_WIN, "关掉当前用户的主窗口（右下角“退出”用）", r"""pub fn handle_custom_client_staging_dir_before_update(
""", r"""/// ZyDesk: close the main windows of the current user session ("Quit" in the tray
/// menu). Other sessions and the background service are left alone.
pub fn zy_close_main_windows() {
    let app_exe_name = format!("{}.exe", crate::get_app_name());
    let session = get_current_process_session_id();
    let pids = crate::platform::get_pids_of_process_with_args::<_, &str>(&app_exe_name, &[])
        .into_iter()
        .filter(|pid| get_session_id_of_process(pid.as_u32()) == session)
        .collect::<Vec<_>>();
    if !pids.is_empty() {
        allow_err!(kill_process_by_pids(&app_exe_name, pids));
    }
}

pub fn handle_custom_client_staging_dir_before_update(
""")

# ---------------------------------------------------------------- 9. 自动升级（Rust）
#
# 官方自带一套升级流程：升级信息带 ed25519 签名，安装包的大小和 SHA-256 写在签了名的
# 升级信息里，下载完要逐项核对才会安装。这里只改四件事：
#   - 去哪里查：自己服务器的 21120 端口（官方写死的是 RustDesk 的 GitHub 发布页）
#   - 认谁的签名：自己的钥匙（官方认的是 RustDesk 的钥匙）
#   - 和谁比新旧：自己的版本号 ZY_VERSION（官方比的是 1.5.5 这种内核版本号）
#   - 改了名字的版本也检查（官方对改名版本是关掉的）
# 服务器现在没有域名和证书，所以这一个地址允许走普通 HTTP；内容有签名保护，改不了。

patch(RS_COMMON, "升级：自己的版本号和升级地址", r"""pub fn check_software_update() {
    if is_custom_client() {
        return;
    }
""", r"""// ---- ZyDesk: our own update channel ----
// Update files are published on the built-in server and served over plain HTTP on
// ZY_UPDATE_PORT. Integrity does not depend on the transport: the update metadata
// is signed (ed25519, key in update_metadata.rs) and the installer's size and
// SHA-256 are part of the signed metadata.
pub const ZY_VERSION: &str = "__ZY_VERSION__";
const ZY_UPDATE_ENABLED: bool = __ZY_UPDATE_ENABLED__;
const ZY_UPDATE_PORT: u16 = 21120;

/// "http://<built-in server>:21120/", or None when updates are not set up.
pub(crate) fn zy_update_base() -> Option<String> {
    if !ZY_UPDATE_ENABLED {
        return None;
    }
    let server = hbb_common::config::PROD_RENDEZVOUS_SERVER
        .read()
        .unwrap()
        .trim()
        .to_owned();
    let host = if server.starts_with('[') {
        match server.find(']') {
            Some(i) => server[..=i].to_owned(),
            None => return None,
        }
    } else {
        match server.matches(':').count() {
            0 => server.clone(),
            1 => server.split(':').next().unwrap_or_default().to_owned(),
            _ => format!("[{}]", server),
        }
    };
    if host.is_empty() {
        return None;
    }
    Some(format!("http://{}:{}/", host, ZY_UPDATE_PORT))
}

/// True for URLs that live under our own update server.
pub(crate) fn zy_is_update_url(url: &str) -> bool {
    match zy_update_base() {
        Some(base) => url.starts_with(&base),
        None => false,
    }
}

/// True when this process is the installed program, not a copy that the downloaded
/// exe unpacked into its temporary folder.
#[cfg(target_os = "windows")]
pub(crate) fn zy_is_installed_copy() -> bool {
    if crate::platform::is_cur_exe_the_installed() {
        return true;
    }
    // The same file reached through another spelling of the path (short names, links).
    let (_, _, _, installed_exe) = crate::platform::get_install_info();
    match (
        std::env::current_exe().and_then(std::fs::canonicalize),
        std::fs::canonicalize(&installed_exe),
    ) {
        (Ok(current), Ok(installed)) => current == installed,
        _ => false,
    }
}

/// True when a plain double-click on the downloaded single-file exe should open the
/// setup window: this build is not installed yet, or an older one is. (With the same
/// or a newer build installed, core_main opens the installed program instead.)
#[cfg(target_os = "windows")]
pub(crate) fn zy_wants_setup() -> bool {
    // Only a plain double-click, and only when started by the single-file exe, which
    // passes its own file name in this variable.
    if std::env::args().count() != 1
        || std::env::var_os(PORTABLE_APPNAME_RUNTIME_ENV_KEY).is_none()
        || config::is_disable_installation()
    {
        return false;
    }
    if zy_is_installed_copy() {
        return false;
    }
    // A copy of the installer whose file name says "Lite" or "Portable" is the
    // no-install edition: it runs right away instead of offering to install.
    // The program's own name at the start of the file name does not count.
    let zy_packer = std::env::var(PORTABLE_APPNAME_RUNTIME_ENV_KEY)
        .unwrap_or_default()
        .to_lowercase();
    let zy_own_name = get_app_name().to_lowercase();
    let zy_rest = zy_packer.strip_prefix(&zy_own_name).unwrap_or(&zy_packer);
    if ["_lite", "-lite", " lite", "portable"]
        .iter()
        .any(|mark| zy_rest.contains(mark))
    {
        return false;
    }
    !crate::platform::is_installed() || crate::ui_interface::is_installed_lower_version()
}

/// ZyDesk: "Check for updates" on the About page. Unlike the check at start-up it
/// always answers: the window gets a `zy_update_checked` event whose `status` is
/// "new" (with the `url`), "latest", "error" (the server could not be asked),
/// "portable" (this copy is not the installed program) or "off" (no update channel).
pub fn zy_check_update_manual() {
    std::thread::spawn(|| {
        let status = zy_manual_update_status();
        log::info!("Manual update check: {}", status);
        #[cfg(feature = "flutter")]
        {
            let url = if status == "new" {
                SOFTWARE_UPDATE_URL.lock().unwrap().clone()
            } else {
                String::new()
            };
            let mut m = HashMap::new();
            m.insert("name", "zy_update_checked");
            m.insert("status", status);
            m.insert("url", &url);
            if let Ok(data) = serde_json::to_string(&m) {
                let _ = crate::flutter::push_global_event(crate::flutter::APP_TYPE_MAIN, data);
            }
        }
    });
}

fn zy_manual_update_status() -> &'static str {
    if zy_update_base().is_none() {
        return "off";
    }
    #[cfg(target_os = "windows")]
    if !zy_is_installed_copy() {
        return "portable";
    }
    match do_check_software_update() {
        Ok(()) => {
            if SOFTWARE_UPDATE_URL.lock().unwrap().is_empty() {
                "latest"
            } else {
                "new"
            }
        }
        Err(err) => {
            log::warn!("Manual update check failed: {}", err);
            "error"
        }
    }
}

pub fn check_software_update() {
    // ZyDesk: renamed builds check too, against our own update server.
    if zy_update_base().is_none() {
        return;
    }
    // ZyDesk: only the installed copy looks for updates. A copy started by
    // double-clicking the downloaded exe runs out of the packer's unpack folder,
    // which is the very folder a new version gets unpacked into: its files are in
    // use, cannot be replaced, and the update would install a half-old program.
    #[cfg(target_os = "windows")]
    if !zy_is_installed_copy() {
        return;
    }
""")

patch(RS_COMMON, "升级：发布地址必须在自己的升级服务器上", r"""    let url = url::Url::parse(update_url)?;
    if url.scheme() != "https" || url.host_str() != Some("github.com") {
        bail!(
            "Update URL is not a GitHub HTTPS release URL: {}",
            update_url
        );
    }
    if url_has_explicit_port(update_url)
        || url.port().is_some()
        || !url.username().is_empty()
        || url.password().is_some()
    {
        bail!(
            "Update URL must not contain credentials or an explicit port: {}",
            update_url
        );
    }
""", r"""    let url = url::Url::parse(update_url)?;
    // ZyDesk: release URLs must live under our own update server.
    if !zy_is_update_url(update_url) || !url.username().is_empty() || url.password().is_some() {
        bail!("Update URL is not on the update server: {}", update_url);
    }
""")

patch(RS_COMMON, "升级：和自己的版本号比新旧", r"""    if get_version_number(&latest_release_version) > get_version_number(crate::VERSION) {
""", r"""    if get_version_number(&latest_release_version) > get_version_number(ZY_VERSION) {
""")

patch(RS_COMMON, "升级：去自己的服务器查最新版本", r"""    let (request, url) =
        hbb_common::version_check_request(hbb_common::VER_TYPE_RUSTDESK_CLIENT.to_string());
    let proxy_conf = Config::get_socks();
""", r"""    // ZyDesk: ask our own update server (a small static file) instead of RustDesk's API.
    let Some(zy_base) = zy_update_base() else {
        clear_software_update_url();
        return Ok(());
    };
    let url = format!("{zy_base}rustdesk/rustdesk/releases/latest.json");
    let proxy_conf = Config::get_socks();
""")

patch(RS_COMMON, "升级：查询改成普通的读取", r"""client.post(&url).json(&request).send().await""",
      r"""client.get(&url).send().await""", count=2)

patch(RS_ARTIFACT, "升级：升级信息和安装包都从自己的服务器取", r"""    let expected_artifact_url_prefix =
        format!("https://github.com/rustdesk/rustdesk/releases/download/{release_id}/");
""", r"""    // ZyDesk: metadata and installer come from our own update server.
    let Some(zy_base) = crate::common::zy_update_base() else {
        bail!("No update server is built in");
    };
    let expected_artifact_url_prefix =
        format!("{zy_base}rustdesk/rustdesk/releases/download/{release_id}/");
""")

patch(RS_ARTIFACT, "升级：只接受自己服务器上的安装包地址", r"""    // Check the raw prefix before Url normalizes default ports.
    if !url.starts_with("https://github.com/")
        || parsed.scheme() != "https"
        || parsed.host_str() != Some("github.com")
        || !parsed.username().is_empty()
        || parsed.password().is_some()
        || parsed.port().is_some()
        || parsed.query().is_some()
        || parsed.fragment().is_some()
    {
        return None;
    }
""", r"""    // ZyDesk: only files under our own update server are accepted.
    if !crate::common::zy_is_update_url(url)
        || !parsed.username().is_empty()
        || parsed.password().is_some()
        || parsed.query().is_some()
        || parsed.fragment().is_some()
    {
        return None;
    }
""")

patch(RS_HTTP, "升级：自己的升级地址允许走 HTTP（同步）", r"""pub fn create_http_client_with_url_strict(url: &str) -> ResultType<SyncClient> {
    let parsed_url = url::Url::parse(url)?;
    if parsed_url.scheme() != "https" {
""", r"""pub fn create_http_client_with_url_strict(url: &str) -> ResultType<SyncClient> {
    let parsed_url = url::Url::parse(url)?;
    // ZyDesk: our own update server has no certificate yet; what it serves is
    // protected by the ed25519 signature and the SHA-256 in the signed metadata.
    if parsed_url.scheme() != "https" && !crate::common::zy_is_update_url(url) {
""")

patch(RS_HTTP, "升级：自己的升级地址允许走 HTTP（异步）", r"""pub async fn create_http_client_async_with_url_strict(url: &str) -> ResultType<AsyncClient> {
    let parsed_url = url::Url::parse(url)?;
    if parsed_url.scheme() != "https" {
""", r"""pub async fn create_http_client_async_with_url_strict(url: &str) -> ResultType<AsyncClient> {
    let parsed_url = url::Url::parse(url)?;
    // ZyDesk: see create_http_client_with_url_strict above.
    if parsed_url.scheme() != "https" && !crate::common::zy_is_update_url(url) {
""")

patch(RS_META, "升级：只认自己的签名钥匙", r"""const TRUSTED_UPDATE_KEYS: &[TrustedUpdateKey] = &[TrustedUpdateKey {
    key_id: "2026-ed25519-main",
    algorithm: SIGNATURE_ALGORITHM,
    public_key: [
        52, 214, 32, 65, 191, 134, 137, 75, 157, 74, 67, 221, 150, 161, 118, 215, 218, 35, 236,
        156, 127, 120, 133, 156, 197, 141, 37, 22, 47, 106, 181, 177,
    ],
}];
""", r"""// ZyDesk: only update metadata signed with our own key is trusted.
const TRUSTED_UPDATE_KEYS: &[TrustedUpdateKey] = &[TrustedUpdateKey {
    key_id: "zydesk-ed25519-1",
    algorithm: SIGNATURE_ALGORITHM,
    public_key: [
        __ZY_PUBKEY_BYTES__,
    ],
}];
""")

# ---------------------------------------------------------------- 9b. 升级不能装出“半新半旧”的程序（版本 3）
#
# （版本 5）同一处再加一条：没装过、或者装的是旧版时，双击下载的 exe 直接进入安装界面。
#
# 下载的那个 exe 是个“自解压包”：双击时先把程序解压到 %LOCALAPPDATA%\<程序名小写>，再从那里运行。
# 升级时，新版本的包也是先解压到同一个文件夹，再从那里把文件拷进安装目录。
# 如果这时有一份程序正从这个文件夹里运行，它用着的文件就换不掉，而官方代码不检查写入是否成功，
# 结果装进去的是“界面新、核心旧”的一套。下面三处一起把这个洞堵上。

patch(RS_MAIN, "没装过或装的是旧版时，双击下载的 exe 直接进入安装界面", r"""    let click_setup = cfg!(windows) && args.is_empty() && crate::common::is_setup(&arg_exe);
""", r"""    // ZyDesk: a plain double-click on the downloaded exe opens the setup window when
    // this build is not installed yet, or an older one is. The setup window is started
    // as a new process with `--install` on its command line, the same way the "Install"
    // button opens it: the window code goes by the real command line to give the setup
    // window its own title, to bring it to the front, and to let it open while a window
    // of an older installed version still exists (which would otherwise just be shown).
    #[cfg(windows)]
    if crate::common::zy_wants_setup() && crate::run_me(vec!["--install"]).is_ok() {
        return None;
    }
    let click_setup = cfg!(windows) && args.is_empty() && crate::common::is_setup(&arg_exe);
""")

patch(RS_UI, "安装：三步流程（失败回到第一步，成功显示“安装完成”，点“立即体验”才打开软件）", r"""#[inline]
pub fn install_me(_options: String, _path: String, _silent: bool, _debug: bool) {
    #[cfg(windows)]
    std::thread::spawn(move || {
        if let Err(err) = crate::platform::windows::install_me(&_options, _path, _silent, _debug) {
            log::error!("Installation failed: {err:#}");
            if !_silent
                && !err
                    .downcast_ref::<::windows::core::Error>()
                    .is_some_and(|err| {
                        err.code() == ::windows::Win32::Foundation::ERROR_CANCELLED.to_hresult()
                    })
            {
                crate::platform::windows::message_box(&format!("Installation failed:\n{err:#}!"));
            }
        }
        std::process::exit(0);
    });
}

""", r"""/// ZyDesk: tell the setup window how the installation went: "zy_install_stopped"
/// (the permission prompt was declined, or it failed) or "zy_install_done".
#[cfg(all(windows, feature = "flutter"))]
fn zy_notify_setup(name: &str) -> bool {
    let mut m = std::collections::HashMap::new();
    m.insert("name", name);
    match serde_json::to_string(&m) {
        Ok(data) => {
            crate::flutter::push_global_event(crate::flutter::APP_TYPE_MAIN, data) == Some(true)
        }
        Err(_) => false,
    }
}

#[inline]
pub fn install_me(_options: String, _path: String, _silent: bool, _debug: bool) {
    #[cfg(windows)]
    std::thread::spawn(move || {
        // ZyDesk: the "Launch now" button on the last page of the setup window.
        if _options == "zy:launch" {
            // Returns once the program's window is there (or after a few seconds).
            crate::platform::windows::zy_launch_installed();
            std::process::exit(0);
        }
        // ZyDesk: with "zyfinish" in the options, the setup window stays open after
        // the installation and shows its last page ("done"). The installed program
        // is opened from there, not automatically.
        let zy_finish_page = !_silent && _options.contains("zyfinish");
        // ZyDesk: from the setup window, the installation itself is done by a hidden
        // helper copy of this program that Windows starts with administrator rights.
        // The permission prompt then names this program (not a command window).
        // A silent or debug installation is done the original way.
        let zy_result = if _silent || _debug {
            crate::platform::windows::install_me(&_options, _path, _silent, _debug)
        } else {
            crate::platform::windows::zy_install_via_helper(&_options, &_path)
        };
        if let Err(err) = zy_result {
            log::error!("Installation failed: {err:#}");
            if !_silent
                && !err
                    .downcast_ref::<::windows::core::Error>()
                    .is_some_and(|err| {
                        err.code() == ::windows::Win32::Foundation::ERROR_CANCELLED.to_hresult()
                    })
            {
                crate::platform::windows::zy_warning_box(&format!(
                    "{}\n\n{err:#}",
                    crate::lang::translate("Installation failed, please try again.".to_owned())
                ));
            }
            // ZyDesk: after a declined permission prompt or a failed installation,
            // stay on the setup window so the user can simply try again.
            #[cfg(feature = "flutter")]
            {
                if !_silent && zy_notify_setup("zy_install_stopped") {
                    return;
                }
            }
        } else if zy_finish_page {
            #[cfg(feature = "flutter")]
            {
                if zy_notify_setup("zy_install_done") {
                    return;
                }
            }
            // The window could not be told: open the installed program right away.
            crate::platform::windows::zy_launch_installed();
        } else if !_silent && !_debug {
            // ZyDesk: installed through the helper for a page without a last step. The
            // helper does not open the program (it has administrator rights), so it
            // is opened from here, as the original code did at this point.
            crate::platform::windows::zy_launch_installed();
        }
        std::process::exit(0);
    });
}

""")

patch(RS_WIN, "安装：留在“安装完成”那一页时，不自动打开主界面", r"""    run_after_run_cmds(silent);
    Ok(())
}
""", r"""    // ZyDesk: with "zyfinish" the setup window shows its "done" page and opens the
    // program from there; only the tray icon is started here.
    run_after_run_cmds(silent || options.contains("zyfinish"));
    Ok(())
}
""")

patch(RS_WIN, "安装：“立即体验”打开已安装的软件", r"""fn run_after_run_cmds(silent: bool) {
    let (_, _, _, exe) = get_install_info();
""", r"""fn zy_hex(text: &str) -> String {
    text.bytes().map(|b| format!("{:02x}", b)).collect()
}

fn zy_unhex(hex: &str) -> Option<String> {
    if hex.len() % 2 != 0 || !hex.bytes().all(|b| b.is_ascii_hexdigit()) {
        return None;
    }
    let bytes = (0..hex.len())
        .step_by(2)
        .map(|i| u8::from_str_radix(&hex[i..i + 2], 16).ok())
        .collect::<Option<Vec<u8>>>()?;
    String::from_utf8(bytes).ok()
}

/// ZyDesk: set when this process is the hidden helper of the setup window (see
/// `zy_install_via_helper`): the process id of the setup window, the install options
/// and the install path. They come as `--zy-install <pid>,<hex>,<hex>`: the second
/// argument is made of digits, the letters a to f and commas only, so no path can be
/// split or changed by the command line's quoting rules.
pub fn zy_helper_request() -> Option<(u32, String, String)> {
    let mut args = std::env::args().skip(1);
    if args.next()? != "--zy-install" {
        return None;
    }
    let rest = args.next()?;
    if args.next().is_some() {
        return None;
    }
    let mut parts = rest.split(',');
    let pid = parts.next()?.parse::<u32>().ok()?;
    let options = zy_unhex(parts.next()?)?;
    let path = zy_unhex(parts.next()?)?;
    if parts.next().is_some() {
        return None;
    }
    Some((pid, options, path))
}

/// ZyDesk: install from the setup window. The work is done by a hidden helper copy of
/// this program that Windows starts with administrator rights, so the permission
/// prompt shows this program's own name instead of a command window, and it comes at
/// the moment "Install" is pressed. The setup window itself keeps the ordinary rights
/// of the logged-in user, and so do the tray icon and the program it opens afterwards.
///
/// A declined permission prompt comes back as the same error as before, so the
/// caller's handling of it is unchanged.
pub fn zy_install_via_helper(options: &str, path: &str) -> ResultType<()> {
    let exe = std::env::current_exe()?;
    let parameters = format!(
        "--zy-install {},{},{}",
        std::process::id(),
        zy_hex(options),
        zy_hex(path.trim_end_matches('\\'))
    );
    let process = installer_shell::launch_elevated(&exe, &parameters, false)?;
    let exit_code = process.wait()?;
    if exit_code != 0 {
        bail!(
            "{} {}",
            crate::lang::translate("Error code".to_owned()),
            exit_code
        );
    }
    // The tray icon, with the rights of the logged-in user (the helper leaves it to us).
    let (_, _, _, installed_exe) = get_install_info();
    allow_err!(std::process::Command::new(&installed_exe)
        .arg("--tray")
        .env_remove(PORTABLE_APPNAME_RUNTIME_ENV_KEY)
        .spawn());
    Ok(())
}

/// ZyDesk: the hidden helper itself. Installs with the options and path it was given
/// and reports the result as its exit code: 0 done, 1 failed, 2 bad arguments.
pub fn zy_install_helper_main() -> i32 {
    let Some((_, options, path)) = zy_helper_request() else {
        log::error!("The setup helper was started with unusable arguments");
        return 2;
    };
    match install_me(&options, path.clone(), true, false) {
        Ok(_) => {
            zy_localize_uninstall_shortcuts(&path);
            0
        }
        Err(err) => {
            log::error!("Installation failed: {err:#}");
            1
        }
    }
}

/// ZyDesk: the two "Uninstall <name>" shortcuts (in the Start menu folder and in the
/// install folder) get a name in the language of the interface, for example
/// "卸载 <name>". Uninstalling removes both folders, whatever the files are called.
fn zy_localize_uninstall_shortcuts(path: &str) {
    let app_name = crate::get_app_name();
    let label = crate::lang::translate("Uninstall".to_owned());
    if label.is_empty()
        || label == "Uninstall"
        || label.contains(['\\', '/', ':', '*', '?', '"', '<', '>', '|'])
    {
        return;
    }
    let (_, default_path, _, _) = get_default_install_info();
    let install_dir = if path.is_empty() {
        default_path
    } else {
        path.trim_end_matches('\\').to_owned()
    };
    let mut dirs = vec![PathBuf::from(install_dir)];
    if let Some(program_data) = std::env::var_os("ProgramData") {
        dirs.push(
            PathBuf::from(program_data)
                .join("Microsoft\\Windows\\Start Menu\\Programs")
                .join(&app_name),
        );
    }
    for dir in dirs {
        let from = dir.join(format!("Uninstall {app_name}.lnk"));
        if !from.is_file() {
            continue;
        }
        let to = dir.join(format!("{label} {app_name}.lnk"));
        if let Err(err) = fs::rename(&from, &to) {
            log::warn!("Failed to rename {}: {}", from.display(), err);
        }
    }
}

/// ZyDesk: a warning box of this program's own: its name as the title, in front of
/// the other windows, and exactly the text it is given.
pub fn zy_warning_box(text: &str) {
    let text = wide_string(text);
    let caption = wide_string(&crate::get_app_name());
    unsafe {
        MessageBoxW(
            null_mut(),
            text.as_ptr(),
            caption.as_ptr(),
            MB_OK | MB_ICONWARNING | MB_SETFOREGROUND | MB_TOPMOST,
        );
    }
}

/// ZyDesk: "Quit" in the tray menu while someone is connected: say what happens, and
/// ask. Waits for the answer: true when the program should quit; "No" is preselected.
pub fn zy_confirm_quit() -> bool {
    let text = wide_string(&format!(
        "{}\n\n{}",
        crate::lang::translate(
            "This computer is being controlled remotely. If you quit, the connection ends at once, and the computer cannot be controlled again until this program is opened on it."
                .to_owned()
        ),
        crate::lang::translate("Are you sure you want to quit?".to_owned()),
    ));
    let caption = wide_string(&crate::get_app_name());
    let answer = unsafe {
        MessageBoxW(
            null_mut(),
            text.as_ptr(),
            caption.as_ptr(),
            MB_YESNO | MB_ICONWARNING | MB_DEFBUTTON2 | MB_SETFOREGROUND | MB_TOPMOST,
        )
    };
    answer == IDYES
}

/// ZyDesk: `--uninstall` the way people meet it (the Start menu, "Apps" in the Windows
/// settings): ask first, then let Windows ask for permission for this program itself
/// instead of for a command window. Returns true when this process should go on and
/// uninstall; false when there is nothing more to do here (the answer was no, or a
/// copy with administrator rights has taken over).
///
/// `--zy-yes` after `--uninstall` skips the question (the copy with administrator
/// rights is started that way; scripts can use it too).
pub fn zy_uninstall_prelude(args: &[String]) -> bool {
    if !args.iter().any(|arg| arg == "--zy-yes") {
        let text = wide_string(&format!(
            "{}\n\n{}",
            crate::lang::translate("Are you sure you want to uninstall RustDesk?".to_owned()),
            crate::lang::translate(
                "After uninstalling, other devices can no longer control this device remotely."
                    .to_owned()
            ),
        ));
        let caption = wide_string(&crate::get_app_name());
        let answer = unsafe {
            MessageBoxW(
                null_mut(),
                text.as_ptr(),
                caption.as_ptr(),
                MB_YESNO | MB_ICONQUESTION | MB_DEFBUTTON2 | MB_SETFOREGROUND | MB_TOPMOST,
            )
        };
        if answer != IDYES {
            return false;
        }
    }
    if is_elevated(None).unwrap_or(false) {
        return true;
    }
    let Ok(exe) = std::env::current_exe() else {
        return true;
    };
    match installer_shell::launch_elevated(&exe, "--uninstall --zy-yes", false) {
        // The copy with administrator rights does the work.
        Ok(_) => false,
        Err(err) => {
            let declined = err
                .downcast_ref::<::windows::core::Error>()
                .is_some_and(|err| {
                    err.code() == ::windows::Win32::Foundation::ERROR_CANCELLED.to_hresult()
                });
            if declined {
                log::info!("The permission prompt was declined; nothing is uninstalled");
                return false;
            }
            // Could not be started that way: uninstall the original way.
            log::warn!("Failed to restart with administrator rights: {err:#}");
            true
        }
    }
}

/// ZyDesk: where the downloaded single-file installer unpacks the program:
/// <the account's local application data>\<name in lower case>. The folder is looked
/// up the same way the installer does it. Says nothing about whether it exists.
fn zy_unpack_dir_path() -> Option<PathBuf> {
    let base = hbb_common::directories_next::BaseDirs::new()?;
    let name = crate::get_app_name().trim().to_lowercase();
    if name.is_empty() {
        return None;
    }
    let dir = base.data_local_dir().join(name);
    if dir.is_absolute() {
        Some(dir)
    } else {
        None
    }
}

/// ZyDesk: that folder, when it clearly is the installer's own: it holds the program
/// and the installer's marker file, and this process does not run from it.
fn zy_unpack_dir() -> Option<PathBuf> {
    let dir = zy_unpack_dir_path()?;
    let app_name = crate::get_app_name();
    if !dir.join(format!("{app_name}.exe")).is_file() || !dir.join("meta.toml").is_file() {
        return None;
    }
    match std::env::current_exe() {
        Ok(exe) if !exe.starts_with(&dir) => Some(dir),
        _ => None,
    }
}

/// ZyDesk: the command that removes that folder, for the end of the uninstall
/// script. Empty when there is no such folder or its path cannot go into a script.
fn zy_remove_unpack_dir_cmd() -> String {
    let Some(dir) = zy_unpack_dir() else {
        return String::new();
    };
    let Some(dir) = dir.to_str() else {
        return String::new();
    };
    if validate_install_value(dir).is_err() {
        return String::new();
    }
    format!("\n    if exist \"{dir}\" rd /s /q \"{dir}\"\n")
}

/// ZyDesk: how long the installer must have been left alone before its files count
/// as left over.
const ZY_UNPACK_IDLE: Duration = Duration::from_secs(10 * 60);

/// ZyDesk: remove what the installer left behind, once nothing uses it any more.
fn zy_remove_unpack_leftovers() {
    let Some(path) = zy_unpack_dir_path() else {
        return;
    };
    // The folder is first moved to this name and then removed.
    let Some(name) = path.file_name() else {
        return;
    };
    let mut old_name = name.to_os_string();
    old_name.push(".zy-old");
    let old = path.with_file_name(old_name);
    // What an earlier round moved away but could not remove completely.
    if old.is_dir() {
        let _ = fs::remove_dir_all(&old);
    }
    let Some(dir) = zy_unpack_dir() else {
        return;
    };
    // The installer rewrites its marker file at the end of every run. A recent
    // marker means the installer has just been used: its setup window may still be
    // open, or an update may still be copying files out of this folder.
    let idle = fs::metadata(dir.join("meta.toml"))
        .and_then(|meta| meta.modified())
        .ok()
        .and_then(|time| time.elapsed().ok());
    if !idle.is_some_and(|idle| idle >= ZY_UNPACK_IDLE) {
        return;
    }
    // A copy that is running keeps its program file in use, and the file cannot be
    // opened for writing then.
    let exe = dir.join(format!("{}.exe", crate::get_app_name()));
    if fs::OpenOptions::new().write(true).open(&exe).is_err() {
        return;
    }
    // Moved aside in one step. Windows refuses this while any program still has a
    // file of the folder open; and once it is done, an installer that is started
    // now finds no folder and unpacks a complete new one.
    if fs::rename(&dir, &old).is_err() {
        return;
    }
    match fs::remove_dir_all(&old) {
        Ok(()) => log::info!("Removed the installer's leftover files in {}", dir.display()),
        Err(err) => log::warn!("Could not remove all of {}: {}", old.display(), err),
    }
}

/// ZyDesk: called once by the tray icon and once by the background server of the
/// installed program. From then on, every half hour, the installer's leftover files
/// under the account of that process are removed if nothing uses them.
pub fn zy_watch_unpack_leftovers() {
    if !crate::common::zy_is_installed_copy() {
        return;
    }
    std::thread::spawn(|| {
        std::thread::sleep(Duration::from_secs(2 * 60));
        loop {
            zy_remove_unpack_leftovers();
            std::thread::sleep(Duration::from_secs(30 * 60));
        }
    });
}

/// ZyDesk: open the main window of the installed program, and come back once that
/// window is there. Used by the "Launch now" button on the last page of the setup
/// window, which closes right afterwards.
pub fn zy_launch_installed() {
    let (_, _, _, exe) = get_install_info();
    let mut cmd = std::process::Command::new(&exe);
    // The setup window runs out of the single-file exe's unpack folder and carries
    // that exe's name in this variable; the installed program must not inherit it.
    cmd.env_remove(PORTABLE_APPNAME_RUNTIME_ENV_KEY);
    // Ask the new window to come to the front (the window code looks for this).
    cmd.env(SET_FOREGROUND_WINDOW, "1");
    match cmd.spawn() {
        Ok(child) => {
            unsafe { winapi::um::winuser::AllowSetForegroundWindow(child.id() as u32) };
            // Wait until the new window exists (6 seconds at most): it takes the front
            // while the setup window is still the one in front, so there is no moment
            // with nothing on screen and the new window does not end up behind others.
            let class_name_utf16 = wide_string(FLUTTER_RUNNER_WIN32_WINDOW_CLASS);
            let window_name_utf16 = wide_string(&crate::get_app_name());
            for _ in 0..60 {
                let window =
                    unsafe { FindWindowW(class_name_utf16.as_ptr(), window_name_utf16.as_ptr()) };
                if !window.is_null() {
                    // Created; give it a moment to draw before the setup window goes.
                    std::thread::sleep(Duration::from_millis(500));
                    break;
                }
                std::thread::sleep(Duration::from_millis(100));
            }
        }
        Err(err) => {
            log::error!("Failed to open the installed program {}: {}", exe, err);
        }
    }
}

fn run_after_run_cmds(silent: bool) {
    let (_, _, _, exe) = get_install_info();
""")

patch(RS_FFI, "“关于”页的“检查更新”按钮", r"""pub fn main_set_common(_key: String, _value: String) {
    #[cfg(target_os = "windows")]
    if _key == "install-printer" && crate::platform::is_win_10_or_greater() {
""", r"""pub fn main_set_common(_key: String, _value: String) {
    // ZyDesk: "Check for updates" on the About page.
    if _key == "zy-check-update" {
        crate::common::zy_check_update_manual();
        return;
    }
    #[cfg(target_os = "windows")]
    if _key == "install-printer" && crate::platform::is_win_10_or_greater() {
""")

patch(RS_WIN, "系统提示框的标题用软件自己的名字", r"""    let caption = "RustDesk Output"
        .encode_utf16()
""", r"""    // ZyDesk: the message box carries the program's own name.
    let caption = crate::get_app_name()
        .encode_utf16()
""")

patch(RS_WIN, "“程序和功能”里显示自己的版本号（安装、更新各一处）", r"""reg add {subkey} /f /v DisplayVersion /t REG_SZ /d \"{version}\"
""", r"""reg add {subkey} /f /v DisplayVersion /t REG_SZ /d \"__ZY_VERSION__\"
""", count=2)

patch(RS_MAIN, "已装了同一版或更新的版本时，双击下载的 exe 直接打开已安装的那一份", r"""    hbb_common::init_log(false, &log_name);
""", r"""    hbb_common::init_log(false, &log_name);

    // ZyDesk: a plain double-click on a downloaded exe, while the same or a newer
    // build is already installed, opens the installed program instead. Otherwise
    // people keep running an old copy out of the unpack folder without noticing.
    // ZY_HANDOFF makes sure this happens at most once, whatever the paths look like.
    #[cfg(windows)]
    if std::env::args().count() == 1
        && std::env::var_os("ZY_HANDOFF").is_none()
        && crate::platform::is_installed()
        && !crate::common::zy_is_installed_copy()
        && !crate::ui_interface::is_installed_lower_version()
    {
        let (_, _, _, zy_installed_exe) = crate::platform::get_install_info();
        match std::process::Command::new(&zy_installed_exe)
            .env("ZY_HANDOFF", "1")
            .env_remove(crate::common::PORTABLE_APPNAME_RUNTIME_ENV_KEY)
            .spawn()
        {
            Ok(_) => {
                log::info!("Opening the installed copy instead: {}", zy_installed_exe);
                return None;
            }
            Err(err) => {
                log::warn!(
                    "Failed to open the installed copy {}: {}",
                    zy_installed_exe,
                    err
                );
            }
        }
    }
""")

# ---------------------------------------------------------------- 9d. 面向客户的开关（版本 7）
#
# 官方软件自带一套“内置开关”（定制版用一份签了名的配置文件打开它们）。这里在程序启动时
# 直接把需要的几个打开，效果和官方的定制版完全一样，走的也是官方自己的判断代码：
#   disable-account / disable-ab     不显示登录、账号页、“我的设备”、“可访问的设备”
#   hide-server-settings / hide-websocket-settings   设置 -> 网络 里不显示服务器和 WebSocket
#   disable-change-id                不显示“更改设备代码”（版本 8）
# 另外还有一个自己的开关 zy-hide-unsupported（版本 8），界面代码读它来决定显不显示
# “UDP / IPv6 / WebRTC 直连”和“Telegram 机器人”。
patch(RS_COMMON, "面向客户的开关：程序启动时打开内置开关", r"""pub fn load_custom_client() {
    #[cfg(debug_assertions)]
""", r"""/// ZyDesk: switches of the customer build, chosen when it is compiled.
pub(crate) const ZY_HIDE_ACCOUNT: bool = __ZY_HIDE_ACCOUNT__;
pub(crate) const ZY_LOCK_SERVER: bool = __ZY_LOCK_SERVER__;

/// ZyDesk: turns on the original program's own built-in switches for this build
/// (a custom client normally gets them from a signed configuration file).
fn zy_builtin_settings() {
    if ZY_HIDE_ACCOUNT {
        // There is no account service yet: no sign-in, no address book, no groups.
        let mut hard = config::HARD_SETTINGS.write().unwrap();
        hard.insert("disable-account".to_owned(), "Y".to_owned());
        hard.insert("disable-ab".to_owned(), "Y".to_owned());
    }
    if ZY_LOCK_SERVER {
        // The server is built in: its settings are not shown.
        let mut builtin = config::BUILTIN_SETTINGS.write().unwrap();
        builtin.insert("hide-server-settings".to_owned(), "Y".to_owned());
        builtin.insert("hide-websocket-settings".to_owned(), "Y".to_owned());
        // What that server cannot do is not offered either: changing the ID, and
        // (read by the settings page) the connection kinds it does not pass on.
        builtin.insert("disable-change-id".to_owned(), "Y".to_owned());
        builtin.insert("zy-hide-unsupported".to_owned(), "Y".to_owned());
    }
}

pub fn load_custom_client() {
    zy_builtin_settings();
    #[cfg(debug_assertions)]
""")


# ---------------------------------------------------------------- 9e. 安装和卸载时的权限确认（版本 7）
#
# 官方的做法：安装界面（普通权限）写好一份命令脚本，请系统用管理员权限启动“命令处理程序”
# 去执行它，所以权限确认框里显示的是“Windows 命令处理程序”。
# 现在：安装界面请系统用管理员权限启动本软件自己的一个不带窗口的“助手”进程，
# 助手再去执行那份脚本（它已经有管理员权限，不会再问第二次）。脚本的生成、保护和执行
# 仍然全部是官方原来的代码，这里只是换了“由谁去请求管理员权限”。
# 安装脚本会关掉所有同名进程（旧版本的窗口、图标等），官方只留下执行安装的那一个；
# 现在安装界面和助手是两个进程，所以两个都要留下。
patch(RS_WIN, "安装：关掉旧进程时，把安装界面也留下", r"""    let filter = if kill_self {
        "".to_string()
    } else {
        format!(" /FI \"PID ne {}\"", get_current_pid())
    };
""", r"""    let filter = if kill_self {
        "".to_string()
    } else {
        // ZyDesk: when this is the setup helper, the setup window that started it is
        // spared as well (both are processes of this program).
        match zy_helper_request() {
            Some((setup_window_pid, _, _)) => format!(
                " /FI \"PID ne {}\" /FI \"PID ne {}\"",
                get_current_pid(),
                setup_window_pid
            ),
            None => format!(" /FI \"PID ne {}\"", get_current_pid()),
        }
    };
""")

patch(RS_WIN, "卸载：不显示命令行窗口，顺带删掉安装包解压出来的文件夹", r"""    run_cmds(get_uninstall(kill_self, true)?, true, "uninstall")
}
""", r"""    // ZyDesk: no console window while uninstalling, and the folder that the
    // downloaded installer unpacked itself into is removed as well.
    let mut zy_cmds = get_uninstall(kill_self, true)?;
    zy_cmds.push_str(&zy_remove_unpack_dir_cmd());
    run_cmds(zy_cmds, false, "uninstall")
}
""")

patch(RS_WIN, "服务器已内置时，文件名里写的服务器不算数", r"""pub fn get_license_from_exe_name() -> ResultType<CustomServer> {
    let mut exe = std::env::current_exe()?.to_str().unwrap_or("").to_owned();
""", r"""pub fn get_license_from_exe_name() -> ResultType<CustomServer> {
    // ZyDesk: with the server built in, a renamed copy of the installer must not be
    // able to point the program at some other server.
    if crate::common::ZY_LOCK_SERVER {
        bail!("The server is built in");
    }
    let mut exe = std::env::current_exe()?.to_str().unwrap_or("").to_owned();
""")

patch(RS_WIN, "临时文件夹里用过的更新安装包也清掉", r"""                if (file_name.starts_with("rustdesk-")
                    && (file_name.ends_with(".msi") || file_name.ends_with(".exe")))
""", r"""                // ZyDesk: our own update downloads are named after the program.
                let zy_own = file_name
                    .to_lowercase()
                    .starts_with(&format!("{}-", crate::get_app_name().to_lowercase()));
                if ((file_name.starts_with("rustdesk-") || zy_own)
                    && (file_name.ends_with(".msi") || file_name.ends_with(".exe")))
""")

patch(RS_MAIN, "安装助手；卸载前先确认", r"""            if args[0] == "--uninstall" {
                if let Err(err) = platform::uninstall_me(true) {
                    log::error!("Failed to uninstall: {}", err);
                }
                return None;
            } else if args[0] == "--update" {
""", r"""            // ZyDesk: the hidden helper of the setup window (it has administrator
            // rights). Its exit code tells the setup window how it went.
            if args[0] == "--zy-install" {
                std::process::exit(crate::platform::windows::zy_install_helper_main());
            }
            if args[0] == "--uninstall" {
                // ZyDesk: ask first; Windows then asks for permission for this program
                // itself, and nothing is shown while it uninstalls.
                if crate::platform::windows::zy_uninstall_prelude(&args) {
                    if let Err(err) = platform::uninstall_me(true) {
                        log::error!("Failed to uninstall: {}", err);
                    }
                }
                return None;
            } else if args[0] == "--update" {
""")

patch(RS_MAIN, "右下角图标运行期间，顺带清掉安装包留下的解压文件夹", r"""        } else if args[0] == "--tray" {
            if !crate::check_process("--tray", true) {
                crate::tray::start_tray();
            }
            return None;
""", r"""        } else if args[0] == "--tray" {
            if !crate::check_process("--tray", true) {
                // ZyDesk: while the tray icon lives, it tidies up what the installer
                // left behind in this user's folders.
                #[cfg(windows)]
                crate::platform::windows::zy_watch_unpack_leftovers();
                crate::tray::start_tray();
            }
            return None;
""")

patch(RS_MAIN, "后台服务那一份同样清理（自动更新时解压在它自己名下的文件夹）", r"""            #[cfg(windows)]
            crate::privacy_mode::restore_reg_connectivity(true, false);
""", r"""            #[cfg(windows)]
            crate::privacy_mode::restore_reg_connectivity(true, false);
            // ZyDesk: an automatic update unpacks the new version under the account of
            // this background process; the same tidying up applies there.
            #[cfg(windows)]
            crate::platform::windows::zy_watch_unpack_leftovers();
""")

# ---------------------------------------------------------------- 9f. 双击安装包后最先出现的小窗（版本 7）
#
# 下载的那个 exe 在解压自己的时候会显示一个小窗：官方是紫灰色底、一个转圈、英文“Loading...”。
# 底色和边框是代码里的两个数，文字是一张 96x32 的小图片（下面 BINARY 那一段换掉它）。
patch(PK_UI, "启动小窗：换成青绿色", r"""const BG_COLOR: [u8; 3] = [90, 90, 120];
const BORDER_COLOR: [u8; 3] = [40, 40, 40];
""", r"""// ZyDesk: the brand colour instead of the original purple-grey.
const BG_COLOR: [u8; 3] = [8, 122, 114];
const BORDER_COLOR: [u8; 3] = [6, 92, 86];
""")

patch(PK_READER, "解压：写文件要报告成没成功", r"""    pub fn write_to_file(&self, prefix: &Path) {
        let p = prefix.join(&self.path);
""", r"""    // ZyDesk: returns false when the file could not be written, for example
    // because a running program still has it open.
    pub fn write_to_file(&self, prefix: &Path) -> bool {
        let p = prefix.join(&self.path);
""")

patch(PK_READER, "解压：内容相同的文件算成功", r"""                // same, skip this file
                println!("skip {}", &self.path);
                return;
""", r"""                // same, skip this file
                println!("skip {}", &self.path);
                return true;
""")

patch(PK_READER, "解压：写不进去就如实报告", r"""        let _ = fs::write(p, self.decompress());
    }
""", r"""        fs::write(p, self.decompress()).is_ok()
    }
""")

patch(PK_MAIN, "升级：有文件没写进去就停下，不拿不完整的文件去安装", r"""    for file in reader.files.iter() {
        file.write_to_file(&dir);
    }
    write_meta(&dir, ts, &metadata_paths);
""", r"""    // ZyDesk: when unpacking for an update, stop if any file could not be written
    // (it is still in use by a running copy). Going on would install a program
    // that is half old and half new.
    let mut zy_failed = 0usize;
    for file in reader.files.iter() {
        if !file.write_to_file(&dir) {
            zy_failed += 1;
        }
    }
    if zy_failed > 0 && _args.first().is_some_and(|arg| arg == "--update") {
        eprintln!("update aborted: {} file(s) could not be written", zy_failed);
        return None;
    }
    write_meta(&dir, ts, &metadata_paths);
""")

patch(PK_MAIN, "升级：记下这次是不是升级", r"""    let mut ui = false;
    let reader = BinaryReader::new()?;
""", r"""    let zy_is_update = args.first().is_some_and(|arg| arg == "--update");
    let mut ui = false;
    let reader = BinaryReader::new()?;
""")

patch(PK_MAIN, "升级：没解压完整就以失败退出，让发起升级的程序知道", r"""        execute(exe, args, ui);
    }
    Ok(())
}
""", r"""        execute(exe, args, ui);
    } else if zy_is_update {
        // ZyDesk: a failing exit code tells the program that started the update
        // that nothing was installed, so it can say so.
        return Err("update aborted: some files are in use".to_owned());
    }
    Ok(())
}
""")

# ---------------------------------------------------------------- 9c. 自己的外观（版本 4）
#
# 思路：凡是能在“全局主题”里定的（颜色、圆角、按钮形状、弹窗、提示、滚动条、菜单），都在
# common.dart 的 MyTheme 里改，这样所有窗口一起变；各个页面自己写死的样式再逐个改。
# 这里只改外观，不改任何功能。

# --- 全局：配色和几个共用的小工具
patch(COMMON, "外观：灰色底改成带一点青色的浅灰", r"""  static const Color grayBg = Color(0xFFEFEFF2);
""", r"""  static const Color grayBg = Color(0xFFEDF2F1);
""")

patch(COMMON, "外观：边框颜色", r"""  static const Color border = Color(0xFFCCCCCC);
  static const Color idColor = Color(0xFF00B6F0);
""", r"""  static const Color border = Color(0xFFCFDAD8);
  static const Color idColor = Color(0xFF0B9A8D);
""")

patch(COMMON, "外观：被控端小窗里的 ID 颜色", r"""  static const Color cmIdColor = Color(0xFF21790B);
""", r"""  static const Color cmIdColor = Color(0xFF065C56);
""")

patch(COMMON, "外观：共用的颜色和小工具", r"""  static const Color hoverBorder = Color(0xFF999999);
""", r"""  static const Color hoverBorder = Color(0xFF7FA6A1);

  // ---- ZyDesk look ----
  static const Color zyInk = Color(0xFF17262A);
  static const Color zyBrandLight = Color(0xFF4FD1C5);

  /// Brand colour that stays readable on the current background.
  static Color zyAccent(BuildContext context) =>
      Theme.of(context).brightness == Brightness.dark ? zyBrandLight : accent;

  /// Background of the bar at the top of every window.
  static Color zyChrome(BuildContext context) =>
      Theme.of(context).brightness == Brightness.dark
          ? const Color(0xFF10201F)
          : const Color(0xFFDCEDEA);

  /// Two-tone background for a device card, picked from a fixed palette.
  static List<Color> zyPeerColors(String key) {
    const palette = <List<Color>>[
      [Color(0xFF0FA396), Color(0xFF087A72)],
      [Color(0xFF3A8FB7), Color(0xFF24688C)],
      [Color(0xFF6C8F5A), Color(0xFF4A6E3C)],
      [Color(0xFFC48A3A), Color(0xFF9C6420)],
      [Color(0xFF8A76B5), Color(0xFF65548F)],
      [Color(0xFF5E7A94), Color(0xFF42596F)],
    ];
    var hash = 0;
    for (var i = 0; i < key.length; i += 1) {
      hash = (hash * 31 + key.codeUnitAt(i)) & 0x7fffffff;
    }
    return palette[hash % palette.length];
  }
""")

patch(COMMON, "外观：列表项的圆角", r"""  static const ListTileThemeData listTileTheme = ListTileThemeData(
    shape: RoundedRectangleBorder(
      borderRadius: BorderRadius.all(
        Radius.circular(5),
      ),
    ),
  );
""", r"""  static const ListTileThemeData listTileTheme = ListTileThemeData(
    shape: RoundedRectangleBorder(
      borderRadius: BorderRadius.all(
        Radius.circular(10),
      ),
    ),
  );
""")

patch(COMMON, "外观：鼠标停留时的小提示", r"""    return TooltipThemeData(
      waitDuration: Duration(seconds: 1, milliseconds: 500),
    );
""", r"""    return TooltipThemeData(
      waitDuration: Duration(milliseconds: 800),
      padding: EdgeInsets.symmetric(horizontal: 10, vertical: 6),
      textStyle: TextStyle(color: Colors.white, fontSize: 12),
      decoration: BoxDecoration(
        color: Color(0xF0143432),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: Color(0x404FD1C5)),
      ),
    );
""")

patch(COMMON, "外观：滚动条细一点、两头圆", r"""    thickness: MaterialStateProperty.all(6),
""", r"""    thickness: MaterialStateProperty.all(5),
    radius: Radius.circular(3),
""")

# --- 全局：浅色主题
patch(COMMON, "外观（浅色）：鼠标停留的底色", r"""    hoverColor: Color.fromARGB(255, 224, 224, 224),
""", r"""    hoverColor: Color(0xFFDFEBE9),
""")

patch(COMMON, "外观（浅色）：弹窗", r"""    dialogTheme: DialogTheme(
      elevation: 15,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(18.0),
        side: BorderSide(
          width: 1,
          color: grayBg,
        ),
      ),
    ),
""", r"""    dialogTheme: DialogTheme(
      elevation: 12,
      titleTextStyle: TextStyle(
          fontSize: 17, fontWeight: FontWeight.w600, color: zyInk),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(14.0),
        side: BorderSide(
          width: 1,
          color: Color(0xFFD5E0DE),
        ),
      ),
    ),
""")

patch(COMMON, "外观：输入框的圆角（浅色、深色各一处）", r"""            border: OutlineInputBorder(
              borderRadius: BorderRadius.circular(8),
            ),
          )
        : null,
""", r"""            border: OutlineInputBorder(
              borderRadius: BorderRadius.circular(10),
            ),
          )
        : null,
""", count=2)

patch(COMMON, "外观（浅色）：文字颜色", r"""        titleLarge: TextStyle(fontSize: 19, color: Colors.black87),
        titleSmall: TextStyle(fontSize: 14, color: Colors.black87),
        bodySmall: TextStyle(fontSize: 12, color: Colors.black87, height: 1.25),
        bodyMedium:
            TextStyle(fontSize: 14, color: Colors.black87, height: 1.25),
""", r"""        titleLarge: TextStyle(fontSize: 19, color: MyTheme.zyInk),
        titleSmall: TextStyle(fontSize: 14, color: MyTheme.zyInk),
        bodySmall: TextStyle(fontSize: 12, color: MyTheme.zyInk, height: 1.25),
        bodyMedium:
            TextStyle(fontSize: 14, color: MyTheme.zyInk, height: 1.25),
""")

patch(COMMON, "外观（浅色）：输入框里的提示字", r"""    hintColor: Color(0xFFAAAAAA),
""", r"""    hintColor: Color(0xFF9FB1AE),
""")

patch(COMMON, "外观：文字按钮两头圆（浅色、深色各一处）", r"""              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(18.0),
              ),
            ),
          )
        : mobileTextButtonTheme,
""", r"""              shape: const StadiumBorder(),
            ),
          )
        : mobileTextButtonTheme,
""", count=2)

patch(COMMON, "外观：主按钮和描边按钮两头圆（浅色、深色各两处）", r"""        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(8.0),
        ),
      ),
    ),
""", r"""        shape: const StadiumBorder(),
      ),
    ),
""", count=4)

patch(COMMON, "外观：主按钮不要阴影（浅色、深色各一处）", r"""      style: ElevatedButton.styleFrom(
        backgroundColor: MyTheme.accent,
""", r"""      style: ElevatedButton.styleFrom(
        elevation: 0,
        backgroundColor: MyTheme.accent,
""", count=2)

patch(COMMON, "外观（浅色）：描边按钮", r"""        backgroundColor: grayBg,
        foregroundColor: Colors.black87,
""", r"""        backgroundColor: Colors.white,
        foregroundColor: MyTheme.zyInk,
        side: BorderSide(color: Color(0xFFBFD0CD)),
""")

patch(COMMON, "外观（浅色）：右键菜单的圆角", r"""          borderRadius: BorderRadius.all(Radius.circular(8.0)),
        )),
  ).copyWith(
    extensions: <ThemeExtension<dynamic>>[
      ColorThemeExtension.light,
""", r"""          borderRadius: BorderRadius.all(Radius.circular(12.0)),
        )),
  ).copyWith(
    extensions: <ThemeExtension<dynamic>>[
      ColorThemeExtension.light,
""")

patch(COMMON, "外观（浅色）：各处细边框和高亮", r"""    border: Color(0xFFCCCCCC),
    border2: Color(0xFFBBBBBB),
    border3: Colors.black26,
    highlight: Color(0xFFE5E5E5),
""", r"""    border: Color(0xFFCFDAD8),
    border2: Color(0xFFB7C7C4),
    border3: Colors.black26,
    highlight: Color(0xFFDFEBE9),
""")

# --- 全局：深色主题
patch(COMMON, "外观（深色）：鼠标停留的底色", r"""    hoverColor: Color.fromARGB(255, 45, 46, 53),
    scaffoldBackgroundColor: Color(0xFF18191E),
    dialogBackgroundColor: Color(0xFF18191E),
""", r"""    hoverColor: Color(0xFF243234),
    scaffoldBackgroundColor: Color(0xFF12191B),
    dialogBackgroundColor: Color(0xFF12191B),
""")

patch(COMMON, "外观（深色）：弹窗", r"""    dialogTheme: DialogTheme(
      elevation: 15,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(18.0),
        side: BorderSide(
          width: 1,
          color: Color(0xFF24252B),
        ),
      ),
    ),
""", r"""    dialogTheme: DialogTheme(
      elevation: 12,
      titleTextStyle: TextStyle(
          fontSize: 17, fontWeight: FontWeight.w600, color: Color(0xFFE6EEED)),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(14.0),
        side: BorderSide(
          width: 1,
          color: Color(0xFF2A3836),
        ),
      ),
    ),
""")

patch(COMMON, "外观（深色）：输入框底色", r"""            fillColor: Color(0xFF24252B),
""", r"""            fillColor: Color(0xFF1C2729),
""")

patch(COMMON, "外观（深色）：卡片底色", r"""    cardColor: Color(0xFF24252B),
""", r"""    cardColor: Color(0xFF1C2729),
""")

patch(COMMON, "外观（深色）：描边按钮底色", r"""        backgroundColor: Color(0xFF24252B),
        side: BorderSide(color: Colors.white12, width: 0.5),
""", r"""        backgroundColor: Color(0xFF1C2729),
        side: BorderSide(color: Colors.white24, width: 0.5),
""")

patch(COMMON, "外观（深色）：侧栏底色", r"""      background: Color(0xFF24252B),
    ),
""", r"""      background: Color(0xFF1C2729),
    ),
""")

patch(COMMON, "外观（深色）：右键菜单的圆角", r"""      borderRadius: BorderRadius.all(Radius.circular(8.0)),
    )),
  ).copyWith(
    extensions: <ThemeExtension<dynamic>>[
      ColorThemeExtension.dark,
""", r"""      borderRadius: BorderRadius.all(Radius.circular(12.0)),
    )),
  ).copyWith(
    extensions: <ThemeExtension<dynamic>>[
      ColorThemeExtension.dark,
""")

patch(COMMON, "外观（深色）：远程工具栏的底色", r"""            backgroundColor: MaterialStatePropertyAll(Color(0xFF121212)))),
""", r"""            backgroundColor: MaterialStatePropertyAll(Color(0xFF101A1A)))),
""")

# --- 每个窗口顶上的那一条（标题栏 + 标签）
patch(TABBAR, "标题栏：换成自己的底色", r"""                SizedBox(
                  height:
                      showBottomDivider ? _kTabBarHeight - 1 : _kTabBarHeight,
                  child: _buildBar(),
                ),
""", r"""                SizedBox(
                  height:
                      showBottomDivider ? _kTabBarHeight - 1 : _kTabBarHeight,
                  // ZyDesk: the bar at the top of every window has its own tint.
                  // A Material (not a plain coloured box), so the hover and press
                  // effects of the buttons in the bar are drawn on top of the tint.
                  child: Material(
                    color: MyTheme.zyChrome(context),
                    child: _buildBar(),
                  ),
                ),
""")

patch(TABBAR, "标题栏：显示自己的软件名字", r"""                            child: const Text(
                              "RustDesk",
                              style: TextStyle(fontSize: 13),
                            ).marginOnly(left: 2))
""", r"""                            child: Text(
                              bind.mainGetAppNameSync(),
                              style: const TextStyle(fontSize: 13),
                            ).marginOnly(left: 2))
""")

patch(TABBAR, "标题栏（浅色）：标签和图标的颜色", r"""      selectedTabIconColor: MyTheme.accent,
      unSelectedTabIconColor: Color.fromARGB(255, 162, 203, 241),
      selectedTextColor: Colors.black,
      unSelectedTextColor: Color.fromARGB(255, 112, 112, 112),
      selectedIconColor: Color.fromARGB(255, 26, 26, 26),
      unSelectedIconColor: Color.fromARGB(255, 96, 96, 96),
      dividerColor: Color.fromARGB(255, 238, 238, 238),
      hoverColor: Colors.white54,
      closeHoverColor: Colors.white,
      selectedTabBackgroundColor: Colors.white54);
""", r"""      selectedTabIconColor: MyTheme.accent,
      unSelectedTabIconColor: Color(0xFF8FBFB9),
      selectedTextColor: Color(0xFF0E2B29),
      unSelectedTextColor: Color(0xFF55706D),
      selectedIconColor: Color(0xFF0E2B29),
      unSelectedIconColor: Color(0xFF3F5C59),
      dividerColor: Color(0xFFC3DAD6),
      hoverColor: Color(0x99FFFFFF),
      closeHoverColor: Colors.white,
      selectedTabBackgroundColor: Colors.white);
""")

patch(TABBAR, "标题栏（深色）：标签和图标的颜色", r"""      selectedTabIconColor: MyTheme.accent,
      unSelectedTabIconColor: Color.fromARGB(255, 30, 65, 98),
      selectedTextColor: Colors.white,
      unSelectedTextColor: Color.fromARGB(255, 192, 192, 192),
      selectedIconColor: Color.fromARGB(255, 192, 192, 192),
      unSelectedIconColor: Color.fromARGB(255, 255, 255, 255),
      dividerColor: Color.fromARGB(255, 64, 64, 64),
      hoverColor: Colors.black26,
      closeHoverColor: Colors.black,
      selectedTabBackgroundColor: Colors.black26);
""", r"""      selectedTabIconColor: MyTheme.zyBrandLight,
      unSelectedTabIconColor: Color(0xFF2E5C58),
      selectedTextColor: Colors.white,
      unSelectedTextColor: Color.fromARGB(255, 192, 192, 192),
      selectedIconColor: Color.fromARGB(255, 192, 192, 192),
      unSelectedIconColor: Color.fromARGB(255, 255, 255, 255),
      dividerColor: Color(0xFF233634),
      hoverColor: Color(0x24FFFFFF),
      closeHoverColor: Colors.black,
      selectedTabBackgroundColor: Color(0x33FFFFFF));
""")

# --- 设备列表
patch(PEERTAB, "设备列表：选中的分类用主色", r"""          final color = selected
              ? MyTheme.tabbar(context).selectedTextColor
              : MyTheme.tabbar(context).unSelectedTextColor
""", r"""          final color = selected
              ? MyTheme.zyAccent(context)
              : MyTheme.tabbar(context).unSelectedTextColor
""")

patch(CARD, "设备卡片：圆角", r"""  final double _cardRadius = 16;
  final double _tileRadius = 5;
""", r"""  final double _cardRadius = 14;
  final double _tileRadius = 10;
""")

patch(CARD, "设备卡片（列表样式）：自己的一组渐变色", r"""            decoration: BoxDecoration(
              color: str2color('${peer.id}${peer.platform}', 0x7f),
              borderRadius: isPortrait
""", r"""            decoration: BoxDecoration(
              gradient: LinearGradient(
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
                colors: MyTheme.zyPeerColors('${peer.id}${peer.platform}'),
              ),
              borderRadius: isPortrait
""")

patch(CARD, "设备卡片（方块样式）：自己的一组渐变色", r"""                Expanded(
                  child: Container(
                    color: str2color('${peer.id}${peer.platform}', 0x7f),
                    child: Row(
""", r"""                Expanded(
                  child: Container(
                    decoration: BoxDecoration(
                      gradient: LinearGradient(
                        begin: Alignment.topLeft,
                        end: Alignment.bottomRight,
                        colors:
                            MyTheme.zyPeerColors('${peer.id}${peer.platform}'),
                      ),
                    ),
                    child: Row(
""")

patch(CARD, "设备卡片：在线是绿点，不在线是灰点", r"""              radius: 3, backgroundColor: online ? Colors.green : kColorWarn)));
""", r"""              radius: 3,
              backgroundColor:
                  online ? const Color(0xFF1E9E6A) : Colors.grey)));
""")

# --- 设置页
patch(SETTING, "设置页：标题加粗", r"""        color: _accentColor,
        fontSize: _kTitleFontSize,
        fontWeight: FontWeight.w400,
""", r"""        color: _accentColor,
        fontSize: _kTitleFontSize,
        fontWeight: FontWeight.w700,
""")

patch(SETTING, "设置页：左边的分类改成圆角条", r"""      return SizedBox(
        width: _kTabWidth,
        height: _kTabHeight,
        child: InkWell(
          onTap: () {
            if (selectedTab.value != tab.key) {
              int index = DesktopSettingPage.tabKeys.indexOf(tab.key);
              if (index == -1) {
                return;
              }
              controller.jumpToPage(index);
            }
            selectedTab.value = tab.key;
          },
          child: Row(children: [
            Container(
              width: 4,
              height: _kTabHeight * 0.7,
              color: selected ? _accentColor : null,
            ),
            Icon(
              selected ? tab.selected : tab.unselected,
              color: selected ? _accentColor : null,
              size: 20,
            ).marginOnly(left: 13, right: 10),
            Text(
              translate(tab.label),
              style: TextStyle(
                  color: selected ? _accentColor : null,
                  fontWeight: FontWeight.w400,
                  fontSize: _kContentFontSize),
            ),
          ]),
        ),
      );
""", r"""      // ZyDesk: rounded entries, the selected one filled with a light tint.
      final Color zyColor = MyTheme.zyAccent(context);
      return SizedBox(
        width: _kTabWidth,
        height: _kTabHeight,
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 2),
          child: InkWell(
            borderRadius: BorderRadius.circular(10),
            onTap: () {
              if (selectedTab.value != tab.key) {
                int index = DesktopSettingPage.tabKeys.indexOf(tab.key);
                if (index == -1) {
                  return;
                }
                controller.jumpToPage(index);
              }
              selectedTab.value = tab.key;
            },
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 12),
              decoration: BoxDecoration(
                color: selected ? zyColor.withOpacity(0.12) : null,
                borderRadius: BorderRadius.circular(10),
              ),
              child: Row(children: [
                Icon(
                  selected ? tab.selected : tab.unselected,
                  color: selected ? zyColor : null,
                  size: 20,
                ).marginOnly(right: 10),
                Expanded(
                  child: Text(
                    translate(tab.label),
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                        color: selected ? zyColor : null,
                        fontWeight:
                            selected ? FontWeight.w600 : FontWeight.w400,
                        fontSize: _kContentFontSize),
                  ),
                ),
              ]),
            ),
          ),
        ),
      );
""")

patch(SETTING, "设置页：每一组设置改成描边的圆角块", r"""          child: Card(
            child: Column(
              children: [
                Row(
                  children: [
                    Expanded(
                        child: Text(
                      translate(title),
                      textAlign: TextAlign.start,
                      style: const TextStyle(
                        fontSize: _kTitleFontSize,
                      ),
                    )),
                    ...?title_suffix
                  ],
                ).marginOnly(left: _kContentHMargin, top: 10, bottom: 10),
                ...children
                    .map((e) => e.marginOnly(top: 4, right: _kContentHMargin)),
              ],
            ).marginOnly(bottom: 10),
          ).marginOnly(left: _kCardLeftMargin, top: 15),
""", r"""          // ZyDesk: an outlined, rounded block with a small coloured mark in
          // front of its title, instead of the grey card.
          child: Builder(builder: (context) {
            return Material(
              color: Theme.of(context).cardColor.withOpacity(0.35),
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(14),
                side: BorderSide(color: Theme.of(context).dividerColor),
              ),
              clipBehavior: Clip.antiAlias,
              child: Column(
                children: [
                  Row(
                    children: [
                      Container(
                        width: 4,
                        height: 16,
                        decoration: BoxDecoration(
                          color: MyTheme.accent,
                          borderRadius: BorderRadius.circular(2),
                        ),
                      ).marginOnly(right: 8),
                      Expanded(
                          child: Text(
                        translate(title),
                        textAlign: TextAlign.start,
                        style: const TextStyle(
                          fontSize: 16,
                          fontWeight: FontWeight.w600,
                        ),
                      )),
                      ...?title_suffix
                    ],
                  ).marginOnly(left: _kContentHMargin, top: 12, bottom: 8),
                  ...children.map(
                      (e) => e.marginOnly(top: 4, right: _kContentHMargin)),
                ],
              ).marginOnly(bottom: 10),
            );
          }).marginOnly(left: _kCardLeftMargin, top: 15),
""")

# --- 远程时顶上的工具栏
patch(TOOLBAR, "远程工具栏：按钮的底色", r"""  static Color inactiveColor = Colors.grey[800]!;
  static Color hoverInactiveColor = Colors.grey[850]!;
""", r"""  // ZyDesk: round buttons in the brand's dark tone.
  static Color inactiveColor = const Color(0xFF29423F);
  static Color hoverInactiveColor = const Color(0xFF1D302E);
""")

patch(TOOLBAR, "远程工具栏：按钮改成圆形", r"""  static const double iconRadius = 8;
""", r"""  static const double iconRadius = 16;
""")

patch(TOOLBAR, "远程工具栏：菜单的圆角", r"""  static double menuBorderRadius = isWindows ? 5.0 : 7.0;
""", r"""  static double menuBorderRadius = 10.0;
""")

patch(TOOLBAR, "远程工具栏：菜单项的圆角", r"""  static const double menuButtonBorderRadius = 3.0;
""", r"""  static const double menuButtonBorderRadius = 6.0;
""")

# --- 被控端的小窗（有人连进来时弹出的那个）
patch(CMPAGE, "被控端小窗：顶部换成自己的颜色", r"""            Color(0xff00bfe1),
            Color(0xff0071ff),
""", r"""            Color(0xFF12B3A4),
            Color(0xFF087A72),
""")

# --- 安装界面（版本 5：换成常见的安装界面样式；版本 6：分成三步）
patch(MAIN, "安装界面：窗口小一些", r"""      getHiddenTitleBarWindowOptions(size: Size(800, 600), center: true);
""", r"""      getHiddenTitleBarWindowOptions(size: Size(640, 560), center: true);
""")

# 协议在安装窗口里直接显示，要读随软件带的两个文本文件，所以多引入一个系统库
patch(INSTALL, "安装界面：读协议文件要用到的库", r"""import 'dart:convert';

import 'package:file_picker/file_picker.dart';
""", r"""import 'dart:convert';
import 'dart:io' as zyio;

import 'package:file_picker/file_picker.dart';
""")

patch(INSTALL, "安装界面：不需要最大化按钮", r"""            body: DesktopTab(controller: tabController)),
""", r"""            body: DesktopTab(controller: tabController, showMaximize: false)),
""")

patch(INSTALL, "安装界面：新增状态变量", r"""  final RxBool cancelEnabled = true.obs;
""", r"""  final RxBool cancelEnabled = true.obs;
  // ZyDesk: the setup window's own state.
  static const _zyStoppedEvent = 'zy_install_stopped';
  static const _zyDoneEvent = 'zy_install_done';
  final RxBool zyAgreed = true.obs;
  // Which step is on screen: 0 choose, 1 installing, 2 done.
  final RxInt zyStage = 0.obs;
  // Read once when the window opens: installing changes both answers.
  bool zyWasInstalled = false;
  bool zyWasLower = false;
""")

patch(INSTALL, "安装界面：安装结束后换到对应的那一步", r"""    windowManager.addListener(this);
    super.initState();
""", r"""    windowManager.addListener(this);
    super.initState();
    zyWasInstalled = bind.mainIsInstalled();
    zyWasLower = zyWasInstalled && bind.mainIsInstalledLowerVersion();
    // ZyDesk: when the Windows permission prompt is declined, or the installation
    // fails, come back to the first step instead of staying on "installing".
    platformFFI.registerEventHandler(_zyStoppedEvent, _zyStoppedEvent,
        (Map<String, dynamic> evt) async {
      zyStage.value = 0;
      showProgress.value = false;
      cancelEnabled.value = true;
      btnEnabled.value = true;
    }, replace: true);
    // ZyDesk: installed. Show the last step; the program is opened from there.
    platformFFI.registerEventHandler(_zyDoneEvent, _zyDoneEvent,
        (Map<String, dynamic> evt) async {
      zyStage.value = 2;
      showProgress.value = false;
      btnEnabled.value = true;
    }, replace: true);
""")

patch(INSTALL, "安装界面：关闭时不再接收通知", r"""    windowManager.removeListener(this);
    super.dispose();
""", r"""    platformFFI.unregisterEventHandler(_zyStoppedEvent, _zyStoppedEvent);
    platformFFI.unregisterEventHandler(_zyDoneEvent, _zyDoneEvent);
    windowManager.removeListener(this);
    super.dispose();
""")

patch(INSTALL, "安装界面：新的布局（三步）", r"""  @override
  Widget build(BuildContext context) {
    final double em = 13;
    final isDarkTheme = MyTheme.currentThemeMode() == ThemeMode.dark;
    return Scaffold(
        backgroundColor: null,
        body: SingleChildScrollView(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(translate('Installation'),
                  style: Theme.of(context).textTheme.headlineMedium),
              Table(
                columnWidths: const {
                  0: IntrinsicColumnWidth(),
                  2: IntrinsicColumnWidth(),
                },
                defaultVerticalAlignment: TableCellVerticalAlignment.middle,
                children: [
                  TableRow(
                    children: [
                      Text('${translate('Installation Path')}:')
                          .marginOnly(right: 10),
                      TextField(
                        controller: controller,
                        readOnly: true,
                        decoration: InputDecoration(
                          contentPadding: EdgeInsets.all(0.75 * em),
                        ),
                      ).workaroundFreezeLinuxMint().marginOnly(right: 10),
                      Obx(
                        () => OutlinedButton.icon(
                          icon: Icon(Icons.folder_outlined, size: 16),
                          onPressed:
                              btnEnabled.value ? selectInstallPath : null,
                          style: buttonStyle,
                          label: Text(translate('Change Path')),
                        ),
                      ),
                    ],
                  ),
                  TableRow(
                    children: [
                      const SizedBox.shrink(),
                      ValueListenableBuilder<TextEditingValue>(
                        valueListenable: controller,
                        builder: (context, value, child) =>
                            InstallDirectoryWarning(directoryPath: value.text),
                      ).marginOnly(right: 10),
                      const SizedBox.shrink(),
                    ],
                  ),
                ],
              ).marginSymmetric(vertical: 2 * em),
              Option(startmenu, label: 'Create start menu shortcuts')
                  .marginOnly(bottom: 7),
              Option(desktopicon, label: 'Create desktop icon')
                  .marginOnly(bottom: 7),
              Option(printer, label: 'Install {$appName} Printer'),
              Container(
                  padding: EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: isDarkTheme
                        ? Color.fromARGB(135, 87, 87, 90)
                        : Colors.grey[100],
                    borderRadius: BorderRadius.circular(8),
                    border: Border.all(color: Colors.grey),
                  ),
                  child: Row(
                    children: [
                      Icon(Icons.info_outline_rounded, size: 32)
                          .marginOnly(right: 16),
                      Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(translate('agreement_tip'))
                              .marginOnly(bottom: em),
                          InkWell(
                            hoverColor: Colors.transparent,
                            onTap: () => launchUrlString(
                                'https://rustdesk.com/privacy.html'),
                            child: Tooltip(
                              message: 'https://rustdesk.com/privacy.html',
                              child: Row(children: [
                                Icon(Icons.launch_outlined, size: 16)
                                    .marginOnly(right: 5),
                                Text(
                                  translate('End-user license agreement'),
                                  style: const TextStyle(
                                      decoration: TextDecoration.underline),
                                )
                              ]),
                            ),
                          ),
                        ],
                      )
                    ],
                  )).marginSymmetric(vertical: 2 * em),
              Row(
                children: [
                  Expanded(
                    // NOT use Offstage to wrap LinearProgressIndicator
                    child: Obx(() => showProgress.value
                        ? LinearProgressIndicator().marginOnly(right: 10)
                        : Offstage()),
                  ),
                  Obx(
                    () => OutlinedButton.icon(
                      icon: Icon(Icons.close_rounded, size: 16),
                      label: Text(translate('Cancel')),
                      onPressed: cancelEnabled.value
                          ? () => windowManager.close()
                          : null,
                      style: buttonStyle,
                    ).marginOnly(right: 10),
                  ),
                  Obx(
                    () => ElevatedButton.icon(
                      icon: Icon(Icons.done_rounded, size: 16),
                      label: Text(translate('Accept and Install')),
                      onPressed: btnEnabled.value ? install : null,
                      style: buttonStyle,
                    ),
                  ),
                  Offstage(
                    offstage: bind.installShowRunWithoutInstall(),
                    child: Obx(
                      () => OutlinedButton.icon(
                        icon: Icon(Icons.screen_share_outlined, size: 16),
                        label: Text(translate('Run without install')),
                        onPressed: btnEnabled.value
                            ? () => bind.installRunWithoutInstall()
                            : null,
                        style: buttonStyle,
                      ).marginOnly(left: 10),
                    ),
                  ),
                ],
              )
            ],
          ).paddingSymmetric(horizontal: 4 * em, vertical: 3 * em),
        ));
  }

""", r"""  @override
  Widget build(BuildContext context) {
    // ZyDesk: a setup window in the usual three steps: choose where to install,
    // wait while it installs, and a last page that says it is done.
    return Scaffold(
        backgroundColor: null,
        body: LayoutBuilder(
          builder: (context, constraints) => SingleChildScrollView(
            child: ConstrainedBox(
              constraints: BoxConstraints(minHeight: constraints.maxHeight),
              child: Center(
                child: Container(
                  constraints: const BoxConstraints(maxWidth: 480),
                  padding:
                      const EdgeInsets.symmetric(horizontal: 24, vertical: 16),
                  child: Obx(() {
                    final int zyNow = zyStage.value;
                    if (zyNow == 1) {
                      return _zyInstallingPage(context);
                    }
                    if (zyNow == 2) {
                      return _zyDonePage(context);
                    }
                    return _zyChoosePage(context);
                  }),
                ),
              ),
            ),
          ),
        ));
  }

  TextStyle _zySmallStyle(BuildContext context) {
    return TextStyle(
        fontSize: 13,
        color: Theme.of(context).textTheme.titleLarge?.color?.withOpacity(0.6));
  }

  /// The top of the first two steps: logo, name, version and one line of text.
  List<Widget> _zyHeader(BuildContext context, String hint) {
    final TextStyle zySmall = _zySmallStyle(context);
    return [
      loadIcon(64),
      const SizedBox(height: 12),
      Text(appName,
          style: const TextStyle(fontSize: 26, fontWeight: FontWeight.w700)),
      const SizedBox(height: 2),
      Text('${translate('Version')} $kZyVersion', style: zySmall),
      const SizedBox(height: 8),
      Text(hint, textAlign: TextAlign.center, style: zySmall),
    ];
  }

  /// ZyDesk: the license agreement, shown inside the setup window. The text is
  /// the two files that travel with the program: NOTICE.txt (what this software
  /// is based on and where its source code is) and LICENSE.txt (the full license).
  Future<void> _zyShowLicense() async {
    final List<String> zyParts = [];
    try {
      final String zyDir = dirname(zyio.Platform.resolvedExecutable);
      for (final String zyName in const ['NOTICE.txt', 'LICENSE.txt']) {
        final zyio.File zyFile = zyio.File(join(zyDir, zyName));
        if (zyFile.existsSync()) {
          String zyPart = zyFile.readAsStringSync();
          // Notepad-friendly files start with a byte order mark.
          if (zyPart.startsWith('\uFEFF')) {
            zyPart = zyPart.substring(1);
          }
          zyParts.add(zyPart.replaceAll('\r\n', '\n').trim());
        }
      }
    } catch (e) {
      debugPrint('Failed to read the license files: $e');
    }
    if (zyParts.isEmpty) {
      // The files are not there (a development build): the short notice.
      zyParts.add(
          '$appName ${translate('is based on the open-source software')} RustDesk ${translate('with modifications.')}\n'
          '${translate('This software is released under the GNU AGPL-3.0 license, with no warranty. You may redistribute it under the terms of that license.')}\n'
          'https://www.gnu.org/licenses/agpl-3.0.html');
    }
    if (!mounted) return;
    await showDialog<void>(
      context: this.context,
      builder: (dialogContext) => AlertDialog(
        title: Text(translate('License Agreement')),
        content: SizedBox(
          width: 560,
          height: 340,
          child: SingleChildScrollView(
            child: SelectableText(
              zyParts.join('\n\n----------------------------------------\n\n'),
              style: const TextStyle(fontSize: 12, height: 1.4),
            ),
          ),
        ),
        actions: [
          dialogButton('OK',
              onPressed: () => Navigator.of(dialogContext).pop()),
        ],
      ),
    );
  }

  /// Step 1: where to install, the shortcuts, and the main button.
  Widget _zyChoosePage(BuildContext context) {
    final String zyAction = zyWasInstalled
        ? (zyWasLower ? 'Update now' : 'Reinstall')
        : 'Install now';
    final String zyHint = zyWasInstalled
        ? (zyWasLower
            ? 'An earlier version is installed on this device and will be updated.'
            : 'This version is already installed on this device.')
        : 'Secure and smooth remote control';
    final TextStyle zySmall = _zySmallStyle(context);
    final Color zyAccent = MyTheme.zyAccent(context);
    return Column(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.center,
      children: [
        ..._zyHeader(context, translate(zyHint)),
        const SizedBox(height: 18),
        // Where the program goes: always in view, with a button to change it.
        Align(
          alignment: Alignment.centerLeft,
          child: Text(translate('Installation Path'), style: zySmall),
        ),
        const SizedBox(height: 6),
        Row(
          children: [
            Expanded(
              child: TextField(
                controller: controller,
                readOnly: true,
                decoration: const InputDecoration(
                  contentPadding: EdgeInsets.all(10),
                ),
              ).workaroundFreezeLinuxMint(),
            ),
            const SizedBox(width: 10),
            Obx(() => OutlinedButton(
                  onPressed: btnEnabled.value ? selectInstallPath : null,
                  child: Text(translate('Change Path')),
                )),
          ],
        ),
        ValueListenableBuilder<TextEditingValue>(
          valueListenable: controller,
          builder: (context, value, child) =>
              InstallDirectoryWarning(directoryPath: value.text),
        ),
        const SizedBox(height: 8),
        Row(
          children: [
            Expanded(child: Option(desktopicon, label: 'Create desktop icon')),
            const SizedBox(width: 8),
            Expanded(
                child:
                    Option(startmenu, label: 'Create start menu shortcuts')),
          ],
        ),
        const SizedBox(height: 4),
        Option(printer, label: 'Install {$appName} Printer'),
        const SizedBox(height: 18),
        Obx(() => SizedBox(
              width: 280,
              height: 46,
              child: ElevatedButton(
                onPressed:
                    (btnEnabled.value && zyAgreed.value) ? install : null,
                child: Text(
                  translate(zyAction),
                  style: const TextStyle(fontSize: 16),
                ),
              ),
            )),
        const SizedBox(height: 10),
        Wrap(
          alignment: WrapAlignment.center,
          crossAxisAlignment: WrapCrossAlignment.center,
          children: [
            Obx(() => Checkbox(
                  visualDensity:
                      const VisualDensity(horizontal: -4, vertical: -4),
                  value: zyAgreed.value,
                  onChanged: (v) => btnEnabled.value
                      ? zyAgreed.value = !zyAgreed.value
                      : null,
                )),
            const SizedBox(width: 6),
            Text(translate('I have read and agree to the'), style: zySmall),
            InkWell(
              hoverColor: Colors.transparent,
              onTap: _zyShowLicense,
              child: Text(
                translate('Software License Agreement'),
                style: TextStyle(fontSize: 13, color: zyAccent),
              ),
            ),
          ],
        ),
        Offstage(
          offstage: bind.installShowRunWithoutInstall(),
          child: Obx(() => TextButton(
                onPressed: btnEnabled.value
                    ? () => bind.installRunWithoutInstall()
                    : null,
                child: Text(translate('Run without install')),
              )),
        ),
      ],
    );
  }

  /// Step 2: installing. Nothing to click here.
  Widget _zyInstallingPage(BuildContext context) {
    final TextStyle zySmall = _zySmallStyle(context);
    return Column(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.center,
      children: [
        ..._zyHeader(
            context,
            translate(zyWasLower
                ? 'Updating, please wait...'
                : 'Installing, please wait...')),
        const SizedBox(height: 28),
        const SizedBox(
          width: 320,
          child: LinearProgressIndicator(),
        ),
        const SizedBox(height: 16),
        SelectionArea(
          child: Text(
            '${translate('Installation Path')}: ${controller.text}',
            textAlign: TextAlign.center,
            style: zySmall,
          ),
        ),
      ],
    );
  }

  /// Step 3: done. Shows where the program is, and opens it.
  Widget _zyDonePage(BuildContext context) {
    final TextStyle zySmall = _zySmallStyle(context);
    final Color zyAccent = MyTheme.zyAccent(context);
    final String zyPath = controller.text;
    return Column(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.center,
      children: [
        Icon(Icons.check_circle, size: 64, color: zyAccent),
        const SizedBox(height: 14),
        Text(
            translate(
                zyWasLower ? 'Update complete' : 'Installation complete'),
            style: const TextStyle(fontSize: 26, fontWeight: FontWeight.w700)),
        const SizedBox(height: 8),
        Text(
          '$appName $kZyVersion ${translate('is now installed on this device.')}',
          textAlign: TextAlign.center,
          style: zySmall,
        ),
        const SizedBox(height: 22),
        Align(
          alignment: Alignment.centerLeft,
          child: Text(translate('Installation Path'), style: zySmall),
        ),
        const SizedBox(height: 6),
        Row(
          children: [
            Expanded(
              child: SelectionArea(
                child: Text(zyPath),
              ),
            ),
            const SizedBox(width: 10),
            OutlinedButton(
              onPressed: () => launchUrlString(Uri.file(zyPath).toString()),
              child: Text(translate('Open install location')),
            ),
          ],
        ),
        const SizedBox(height: 26),
        Obx(() => SizedBox(
              width: 280,
              height: 46,
              child: ElevatedButton(
                onPressed: btnEnabled.value
                    ? () {
                        btnEnabled.value = false;
                        // Opens the installed program and closes this window.
                        bind.installInstallMe(options: 'zy:launch', path: '');
                      }
                    : null,
                child: Text(
                  translate('Launch now'),
                  style: const TextStyle(fontSize: 16),
                ),
              ),
            )),
      ],
    );
  }

""")

patch(INSTALL, "安装界面：开始安装时换到第二步，装完留在界面上", r"""      showProgress.value = true;
      String args = '';
      if (startmenu.value) args += ' startmenu';
      if (desktopicon.value) args += ' desktopicon';
      if (printer.value) args += ' printer';
      bind.installInstallMe(options: args, path: installPath);
""", r"""      showProgress.value = true;
      zyStage.value = 1;
      String args = '';
      if (startmenu.value) args += ' startmenu';
      if (desktopicon.value) args += ' desktopicon';
      if (printer.value) args += ' printer';
      // ZyDesk: stay open afterwards and show the "done" step.
      args += ' zyfinish';
      bind.installInstallMe(options: args, path: installPath);
""")

# 任务栏和 Alt+Tab 里显示的窗口名字。官方是“软件名 - Install”，改成“软件名 安装程序”。
# 四个汉字写成 \u 编码，这样这个文件仍然是纯英文字符，不受编译机器的语言设置影响。
patch(RUNNER, "安装界面：窗口名字用中文", r"""    window_title = app_name + L" - Install";
""", r"""    window_title = app_name + L" \u5b89\u88c5\u7a0b\u5e8f";
""")

# --- 设置 -> 网络：服务器已内置时，连同下面两个高级开关一起不显示
# （“禁用 UDP”需要服务器端的一个功能，自己搭的这种服务器没有，开了也不起作用）
patch(SETTING, "设置：服务器已内置时不显示两个网络高级开关", r"""              if (!isWeb)
                futureBuilder(
                  future: bind.mainIsUsingPublicServer(),
""", r"""              // ZyDesk: not offered when the server settings are hidden (the
              // server is built in).
              if (!isWeb && !hideServer)
                futureBuilder(
                  future: bind.mainIsUsingPublicServer(),
""")

# --- 设备列表为空时的图标（官方是一个哭脸）
patch(PEERSVIEW, "空列表：换成中性的图标", r"""                  Icons.sentiment_very_dissatisfied_rounded,
""", r"""                  Icons.devices_other,
""")

# --- 升级时的下载进度条
patch(UPDPROG, "升级：下载进度条换成自己的颜色和粗细", r"""      minHeight: 20,
      borderRadius: BorderRadius.circular(5),
      backgroundColor: Colors.grey[300],
      valueColor: const AlwaysStoppedAnimation<Color>(Colors.blue),
""", r"""      minHeight: 10,
      borderRadius: BorderRadius.circular(5),
      backgroundColor: MyTheme.accent.withOpacity(0.18),
      valueColor: const AlwaysStoppedAnimation<Color>(MyTheme.accent),
""")

# ---------------------------------------------------------------- 9g. 当前服务器用不了的几项；官网链接（版本 8）
#
# WebRTC 直连要靠服务器把双方的额外信息互相转交，自己的服务器只转交 UDP 和 IPv6 直连需要的（版本 10 起），
# 所以 WebRTC 开不开都一样。Telegram 机器人要直接访问 Telegram。
patch(SETTING, "设置页：“启用 UDP 传输”带说明；服务器不转发的 WebRTC 直连，不显示它的开关", r"""        _OptionCheckBox(
          context,
          'Enable UDP hole punching',
          kOptionEnableUdpPunch,
          isServer: false,
        ),
        _OptionCheckBox(
          context,
          'Enable IPv6 P2P connection',
          kOptionEnableIpv6Punch,
          isServer: false,
        ),
      ],
      if (!incomingOnly) ...webrtcOptions(context),
""", r"""        // ZyDesk: this switch covers UDP to the relay as well (src/zy_relay.rs).
        Tooltip(
          message: translate(
              'Keeps the picture smooth over long distances or unstable networks. When off, only TCP is used.'),
          child: _OptionCheckBox(
            context,
            'Enable UDP hole punching',
            kOptionEnableUdpPunch,
            isServer: false,
          ),
        ),
        Tooltip(
          message: translate('Takes effect only when UDP is enabled.'),
          child: _OptionCheckBox(
            context,
            'Enable IPv6 P2P connection',
            kOptionEnableIpv6Punch,
            isServer: false,
          ),
        ),
      ],
      // ZyDesk: WebRTC needs a server that passes its connection details on.
      // Not offered when the build says its server does not.
      if (!incomingOnly && !zyHideUnsupported) ...webrtcOptions(context),
""")

patch(SETTING, "设置页：双重认证里不显示“Telegram 机器人”", r"""          tfa,
          bot,
          trust,
""", r"""          tfa,
          // ZyDesk: the bot needs direct access to Telegram.
          if (!zyHideUnsupported) bot,
          trust,
""")

patch(SETTING, "“关于”页：有官网地址时显示“官方网站”", r"""                    if (_kZyAboutOssLink)
                      _zyLink(context, 'Open-source notices', () {
""", r"""                    if (_kZyWebsite.isNotEmpty)
                      _zyLink(context, 'Official website', () {
                        launchUrlString(_kZyWebsite);
                      }),
                    if (_kZyAboutOssLink)
                      _zyLink(context, 'Open-source notices', () {
""")

# ---------------------------------------------------------------- 9h. 传输：长距离、会丢包的线路（版本 10）
#
# 两个新文件的内容在后面的 NEW_FILES 里；这里是把它们接到原来的代码上。
# 走 UDP 时用的还是官方的 KCP 库，线上的格式不变，所以和旧版本、官方版本都能互通。

patch(RS_LIB, "两个新文件：长距离抗丢包传输、到中继服务器的连接", r"""mod kcp_stream;
""", r"""mod kcp_stream;
mod zy_link;
mod zy_relay;
""")

patch(RS_KCP, "直连：发送和重发改由 zy_link 决定（引用）", r"""    config, log,
    tcp::{DynTcpStream, FramedStream},
    tokio::{self, net::UdpSocket, sync::mpsc, sync::oneshot},
    tokio_util, ResultType, Stream,
};
use kcp_sys::{
    endpoint::{ConnId, KcpEndpoint},
    packet_def::{KcpPacket, KcpPacketHeader},
    stream,
};
use std::{net::SocketAddr, sync::Arc};

pub struct KcpStream {
    endpoint: KcpEndpoint,
    conn_id: ConnId,
    stop_sender: Option<oneshot::Sender<()>>,
}

const KCP_IO_ERR_LOG_INTERVAL: std::time::Duration = std::time::Duration::from_secs(5);
static KCP_SEND_ERR_LOG: hbb_common::log_throttle::LogThrottle =
    hbb_common::log_throttle::LogThrottle::new(KCP_IO_ERR_LOG_INTERVAL);
static KCP_RECV_ERR_LOG: hbb_common::log_throttle::LogThrottle =
    hbb_common::log_throttle::LogThrottle::new(KCP_IO_ERR_LOG_INTERVAL);

impl KcpStream {
    // Opt in to KCP's built-in congestion window (nc=0) instead of the pure turbo profile
    // (nc=1) that has always shipped; see `get_kcp_cc_enabled` for why this is not the default.
    // Sender-side only, so no wire negotiation is needed and either peer may run either profile.
    // Requires kcp-sys from the `rustdesk-patches` branch, which wires the config factory into
    // connection setup (on older revs the factory was stored but never consulted).
    fn apply_kcp_config(endpoint: &mut KcpEndpoint) {
        if crate::get_kcp_cc_enabled() {
            endpoint.set_kcp_config_factory(Box::new(|conv| {
                let mut config = kcp_sys::ffi_safe::KcpConfig::new_turbo(conv);
                config.nc = Some(0);
                config
            }));
        }
    }
""", r"""    config,
    tcp::{DynTcpStream, FramedStream},
    tokio::{self, net::UdpSocket},
    tokio_util, ResultType, Stream,
};
use kcp_sys::{
    endpoint::{ConnId, KcpEndpoint},
    packet_def::KcpPacketHeader,
    stream,
};
use std::{net::SocketAddr, sync::Arc};

use crate::zy_link::{self, Link, LinkStream, Net};

pub struct KcpStream {
    endpoint: KcpEndpoint,
    conn_id: ConnId,
    // ZyDesk: moves the datagrams, and decides what is sent when and what is sent again.
    link: Link,
}

impl KcpStream {
    fn apply_kcp_config(endpoint: &mut KcpEndpoint) {
        endpoint.set_kcp_config_factory(Box::new(zy_link::kcp_config));
    }
""")

patch(RS_KCP, "直连：字节流换成 zy_link 的", r"""    fn create_framed(stream: stream::KcpStream, local_addr: Option<SocketAddr>) -> Stream {
""", r"""    fn create_framed(stream: LinkStream, local_addr: Option<SocketAddr>) -> Stream {
""")

patch(RS_KCP, "直连（被连接的一方）：不再需要单独的停止信号", r"""        let (stop_sender, stop_receiver) = oneshot::channel();
        if let Some(packet) = init_packet {
            if packet.len() >= std::mem::size_of::<KcpPacketHeader>() {
                input.send(packet.into()).await?;
            }
        }
        Self::kcp_io(udp_socket.clone(), input, output, stop_receiver).await;
""", r"""        if let Some(packet) = init_packet {
            if packet.len() >= std::mem::size_of::<KcpPacketHeader>() {
                input.send(packet.into()).await?;
            }
        }
        let link = Link::start(zy_link::CLIENT, Net::Own(udp_socket.clone()), input, output);
""")

patch(RS_KCP, "直连（发起的一方）：不再需要单独的停止信号", r"""        let (stop_sender, stop_receiver) = oneshot::channel();
        Self::kcp_io(udp_socket.clone(), input, output, stop_receiver).await;
""", r"""        let link = Link::start(zy_link::CLIENT, Net::Own(udp_socket.clone()), input, output);
""")

patch(RS_KCP, "直连：建好以后返回的内容", r"""            Ok((
                Self {
                    endpoint,
                    conn_id,
                    stop_sender: Some(stop_sender),
                },
                Self::create_framed(stream, udp_socket.local_addr().ok()),
            ))
""", r"""            let stream = link.stream(stream);
            Ok((
                Self {
                    endpoint,
                    conn_id,
                    link,
                },
                Self::create_framed(stream, udp_socket.local_addr().ok()),
            ))
""", 2)

patch(RS_KCP, "直连：原来的收发循环由 zy_link 代替", r"""
    async fn kcp_io(
        udp_socket: Arc<UdpSocket>,
        input: mpsc::Sender<KcpPacket>,
        mut output: mpsc::Receiver<KcpPacket>,
        mut stop_receiver: oneshot::Receiver<()>,
    ) {
        let udp = udp_socket.clone();
        tokio::spawn(async move {
            let mut buf = vec![0; 1500];
            // Socket errors are ICMP unreachable on a connected UDP socket — advisory, and
            // routine while a hole forms — so treat them as loss and let KCP's pong timeout reap
            // a link that is really dead. One throttle PER DIRECTION: the error is reported once
            // and cleared, so send-ok/recv-err alternates and a shared counter never fires.
            loop {
                tokio::select! {
                    _ = &mut stop_receiver => {
                        log::debug!("KCP io loop received stop signal");
                        break;
                    }
                    Some(data) = output.recv() => {
                        if let Err(e) = udp.send(&data.inner()).await {
                            if let Some(n) = KCP_SEND_ERR_LOG.due() {
                                log::debug!("KCP send error x{n} (treated as loss), last: {e}");
                            }
                            tokio::time::sleep(std::time::Duration::from_millis(10)).await;
                        }
                    }
                    result = udp.recv_from(&mut buf) => {
                        match result {
                            Ok((size, _)) => {
                                if size < std::mem::size_of::<KcpPacketHeader>() {
                                    continue;
                                }
                                input
                                    .send(BytesMut::from(&buf[..size]).into())
                                    .await.ok();
                            }
                            Err(e) => {
                                if let Some(n) = KCP_RECV_ERR_LOG.due() {
                                    log::debug!("KCP recv error x{n} (treated as loss), last: {e}");
                                }
                                tokio::time::sleep(std::time::Duration::from_millis(10)).await;
                            }
                        }
                    }
                    else => {
                        log::debug!("KCP endpoint input closed");
                        break;
                    }
                }
            }
        });
    }
}

impl Drop for KcpStream {
    fn drop(&mut self) {
        if let Some(sender) = self.stop_sender.take() {
            let _ = sender.send(());
        }
    }
}
""", r"""}

impl Drop for KcpStream {
    fn drop(&mut self) {
        self.link.stop();
    }
}
""")

patch(RS_SERVER, "被控端：到中继服务器的连接", r"""    let mut stream = socket_client::connect_tcp(
        socket_client::ipv4_to_ipv6(relay_server, ipv4 || use_ws_proxy),
        CONNECT_TIMEOUT,
    )
    .await?;
    let mut msg_out = RendezvousMessage::new();
    let licence_key""", r"""    let (mut stream, _) = crate::zy_relay::connect(relay_server, ipv4 || use_ws_proxy).await?;
    let mut msg_out = RendezvousMessage::new();
    let licence_key""")

patch(RS_CLIENT, "主控端：到中继服务器的连接，并说明用的是哪种方式", r"""        ipv4: bool,
    ) -> ResultType<Stream> {
        crate::common::check_relay_uuid(&uuid)?;""", r"""        ipv4: bool,
    ) -> ResultType<(Stream, &'static str)> {
        crate::common::check_relay_uuid(&uuid)?;""")

patch(RS_CLIENT, "主控端：到中继服务器的连接（建立）", r"""        let mut conn = connect_tcp(
            ipv4_to_ipv6(relay_server, ipv4 || use_ws_proxy),
            CONNECT_TIMEOUT,
        )
        .await
        .with_context(|| "Failed to connect to relay server")?;
""", r"""        let (mut conn, typ) = crate::zy_relay::connect(relay_server, ipv4 || use_ws_proxy)
            .await
            .with_context(|| "Failed to connect to relay server")?;
""")

patch(RS_CLIENT, "主控端：到中继服务器的连接（返回）", r"""            conn_type: conn_type.into(),
            ..Default::default()
        });
        conn.send(&msg_out).await?;
        Ok(conn)
    }
""", r"""            conn_type: conn_type.into(),
            ..Default::default()
        });
        conn.send(&msg_out).await?;
        Ok((conn, typ))
    }
""")

patch(RS_CLIENT, "主控端：请求中继时也说明用的是哪种方式", r"""        conn_type: ConnType,
        switch_code: &str,
    ) -> ResultType<Stream> {
        let mut succeed = false;""", r"""        conn_type: ConnType,
        switch_code: &str,
    ) -> ResultType<(Stream, &'static str)> {
        let mut succeed = false;""")

patch(RS_CLIENT, "主控端：长距离时，TCP 直连等一等 UDP（丢包时 UDP 快得多）", r"""            let fut = connect_tcp_local(peer, Some(local_addr), connect_timeout);
            direct_futures.push(
                async move {
                    let conn = fut.await?;
                    Ok((conn, None, "TCP", true))
                }
                .boxed(),
            );
""", r"""            let fut = connect_tcp_local(peer, Some(local_addr), connect_timeout);
            direct_futures.push(
                async move {
                    let began = Instant::now();
                    let conn = fut.await?;
                    // ZyDesk: UDP needs one round trip more to connect, but does far better on a
                    // long line. Either this request or the one racing it carries a UDP attempt.
                    crate::zy_relay::give_way_to_udp(began).await;
                    Ok((conn, None, "TCP", true))
                }
                .boxed(),
            );
""")

patch(RS_CLIENT, "主控端：对方要求走中继时，如果还能试 IPv6 直连，中继先等一等", r"""                        let fut = Self::create_relay(
                            &peer,
                            rr.uuid,
                            rr.relay_server,
                            &key,
                            conn_type,
                            my_addr.is_ipv4(),
                        );
""", r"""                        let fut = Self::create_relay(
                            &peer,
                            rr.uuid,
                            rr.relay_server,
                            &key,
                            conn_type,
                            my_addr.is_ipv4(),
                        );
                        // ZyDesk: the relay is ready after one round trip and would always win.
                        let direct_too = !connect_futures.is_empty();
""")

patch(RS_CLIENT, "主控端：对方要求走中继时", r"""                            async move {
                                let conn = fut.await?;
                                Ok((
                                    conn,
                                    None,
                                    if use_ws() { "WebSocket" } else { "Relay" },
                                    false,
                                ))
                            }
""", r"""                            async move {
                                let (conn, typ) = fut.await?;
                                if direct_too {
                                    tokio::time::sleep(crate::zy_relay::GIVE_WAY).await;
                                }
                                Ok((conn, None, typ, false))
                            }
""")

patch(RS_CLIENT, "主控端：WebRTC 失败后改走中继（对方要求走中继时）", r"""                                let mut relay_conn = Self::request_relay(""", r"""                                let (mut relay_conn, relay_typ) = Self::request_relay(""")

patch(RS_CLIENT, "主控端：同上，记下方式", r"""                                conn = relay_conn;
                                typ = if use_ws() { "WebSocket" } else { "Relay" };
""", r"""                                conn = relay_conn;
                                typ = relay_typ;
""")

patch(RS_CLIENT, "主控端：直连不成改走中继", r"""                conn = Self::request_relay(
                    peer_id,
                    relay_server.to_owned(),
                    rendezvous_server,
                    !signed_id_pk.is_empty(),
                    key,
                    token,
                    conn_type,
                    &switch_code,
                )
                .await;
                if let Err(e) = conn {
                    // this direct is mainly used by on_establish_connection_error, so we update it here before bail
                    interface.update_direct(Some(false));
                    bail!("Failed to connect via relay server: {}", e);
                }
                typ = "Relay";
                direct = false;
""", r"""                match Self::request_relay(
                    peer_id,
                    relay_server.to_owned(),
                    rendezvous_server,
                    !signed_id_pk.is_empty(),
                    key,
                    token,
                    conn_type,
                    &switch_code,
                )
                .await
                {
                    Ok((relay_conn, relay_typ)) => {
                        conn = Ok(relay_conn);
                        typ = relay_typ;
                    }
                    Err(e) => {
                        // this direct is mainly used by on_establish_connection_error, so we update it here before bail
                        interface.update_direct(Some(false));
                        bail!("Failed to connect via relay server: {}", e);
                    }
                }
                direct = false;
""")

patch(RS_CLIENT, "主控端：WebRTC 失败后改走中继（直连时）", r"""                    Ok(mut relay_conn) => {
""", r"""                    Ok((mut relay_conn, relay_typ)) => {
""")

patch(RS_CLIENT, "主控端：同上，记下方式", r"""                                conn = relay_conn;
                                typ = "Relay";
                                direct = false;
                                pk
""", r"""                                conn = relay_conn;
                                typ = relay_typ;
                                direct = false;
                                pk
""")

patch(RS_CLIENT, "主控端：不再直接用到的引用", r"""    socket_client::{connect_tcp, connect_tcp_local, ipv4_to_ipv6, new_direct_udp_for_unverified},
""", r"""    socket_client::{connect_tcp, connect_tcp_local, new_direct_udp_for_unverified},
""")

patch(RS_SERVER, "被控端：不再直接用到的引用", r"""    socket_client,
""", r"""""")

patch(RS_COMMON, "UDP / IPv6 直连：没有设置过就按开启处理", r"""    if key == keys::OPTION_ENABLE_UDP_PUNCH
        || key == keys::OPTION_ENABLE_IPV6_PUNCH
        || key == keys::OPTION_ENABLE_WEBRTC
    {
""", r"""    // ZyDesk: our own server passes on what direct connections over UDP and IPv6 need, so these
    // two are on unless they were switched off. WebRTC needs more than it does.
    if key == keys::OPTION_ENABLE_WEBRTC {
""")

patch(RS_COMMON, "UDP / IPv6 的开关：对连到本机的连接也要起作用", r"""pub fn get_udp_punch_enabled() -> bool {
    config::option2bool(
        keys::OPTION_ENABLE_UDP_PUNCH,
        &get_local_option(keys::OPTION_ENABLE_UDP_PUNCH),
    )
}

pub fn get_ipv6_punch_enabled() -> bool {
    config::option2bool(
        keys::OPTION_ENABLE_IPV6_PUNCH,
        &get_local_option(keys::OPTION_ENABLE_IPV6_PUNCH),
    )
}
""", r"""pub fn get_udp_punch_enabled() -> bool {
    zy_transport_enabled(keys::OPTION_ENABLE_UDP_PUNCH)
}

pub fn get_ipv6_punch_enabled() -> bool {
    // ZyDesk: a direct connection over IPv6 uses UDP too.
    get_udp_punch_enabled() && zy_transport_enabled(keys::OPTION_ENABLE_IPV6_PUNCH)
}

/// ZyDesk: these two switches are for connections from this computer and to it. The former are
/// made by the program the user sees, which keeps them among its local options. The latter are
/// made by the background service, which does not see those and is told about the switches
/// through the general options (see `ui_interface::set_local_option`).
fn zy_transport_enabled(key: &str) -> bool {
    let value = if is_server() {
        Config::get_option(key)
    } else {
        get_local_option(key)
    };
    config::option2bool(key, &value)
}
""")

patch(RS_UI, "UDP / IPv6 的开关：也告诉后台服务", r"""    LocalConfig::set_option(key.clone(), value);
""", r"""    // ZyDesk: connections to this computer are made by the background service, which does not
    // see the local options.
    if key == keys::OPTION_ENABLE_UDP_PUNCH || key == keys::OPTION_ENABLE_IPV6_PUNCH {
        set_option(key.clone(), value.clone());
    }
    LocalConfig::set_option(key.clone(), value);
""")

patch(RS_MEDIATOR, "被控端：本机关闭了 UDP 时，按对方没有提出 UDP 处理", r"""        let peer_addr_v6 = hbb_common::AddrMangle::decode(&ph.socket_addr_v6);
        let local_proxy = use_ws() || Config::is_proxy();
""", r"""        // ZyDesk: with UDP switched off on this computer, answer as if it had not been offered.
        let mut ph = ph;
        if !crate::get_udp_punch_enabled() {
            ph.udp_port = 0;
        }
        let peer_addr_v6 = hbb_common::AddrMangle::decode(&ph.socket_addr_v6);
        let local_proxy = use_ws() || Config::is_proxy();
""")

patch(RS_MEDIATOR, "被控端：本机关闭了 IPv6 直连时，不回应 IPv6", r"""        let punch_v6 = peer_addr_v6.port() > 0 && !relay;
""", r"""        let punch_v6 = peer_addr_v6.port() > 0 && !relay && crate::get_ipv6_punch_enabled();
""")

patch(RS_MEDIATOR, "被控端：同上（两台电脑在同一个网络时）", r"""        if peer_addr_v6.port() > 0 && !relay {
""", r"""        if peer_addr_v6.port() > 0 && !relay && crate::get_ipv6_punch_enabled() {
""")

patch(RS_CLIENT, "主控端：UDP 直连用的接口，接收缓冲放大", r"""            if let Ok((socket, addr)) = new_direct_udp_for_unverified(&rendezvous_server).await {
""", r"""            if let Ok((socket, addr)) = new_direct_udp_for_unverified(&rendezvous_server).await {
                let socket = crate::zy_relay::roomy(socket).await;
""")

patch(RS_MEDIATOR, "被控端：UDP 直连用的接口，接收缓冲放大", r"""        let (socket, addr) = new_direct_udp_for(&self.host).await?;
        let data = msg_out.write_to_bytes()?;
""", r"""        let (socket, addr) = new_direct_udp_for(&self.host).await?;
        let socket = crate::zy_relay::roomy(socket).await;
        let data = msg_out.write_to_bytes()?;
""")

patch(RS_COMMON, "IPv6 直连用的接口，接收缓冲放大", r"""        Ok(socket) => {
            if let Ok(local_addr_v6) = socket.local_addr() {
                return Some((
                    Arc::new(socket),
""", r"""        Ok(socket) => {
            let socket = crate::zy_relay::roomy(Arc::new(socket)).await;
            if let Ok(local_addr_v6) = socket.local_addr() {
                return Some((
                    socket,
""")

patch(COMMON, "连接方式的说明：经过中继时，两段各走各的，只有本机这一段用 UDP 才写出来", r"""  if (streamType == 'Relay') {
    streamType = 'TCP';
  }
""", r"""  if (streamType == 'Relay') {
    // ZyDesk: each of the two legs to the relay is TCP or UDP by itself, and this
    // side only knows its own.
    streamType = '';
  }
""")

# ---------------------------------------------------------------- 9i. 正被远程控制时，本机的窗口不锁住（版本 11）

patch(COMMON, "正被远程控制时，主界面和设置页不再变灰、不再锁住", r"""Future<bool> canBeBlocked() async {
  if (isWeb) {
    // Web can only act as a controller, never as a controlled side,
    // so it should never be blocked by a remote session.
    return false;
  }
  // First check control permission
  final controlPermission = await bind.mainGetCommon(
      key: "is-remote-modify-enabled-by-control-permissions");
  if (controlPermission == "true") {
    return false;
  } else if (controlPermission == "false") {
    return true;
  }

  // Check local settings
  var accessMode = await bind.mainGetOption(key: kOptionAccessMode);
  var isCustomAccessMode = accessMode != 'full' && accessMode != 'view';
  var option = option2bool(kOptionAllowRemoteConfigModification,
      await bind.mainGetOption(key: kOptionAllowRemoteConfigModification));
  return accessMode == 'view' || (isCustomAccessMode && !option);
}
""", r"""/// ZyDesk: while this computer is being controlled, its own main window (the home
/// page and the settings) stays usable: it is neither locked nor greyed out. Who
/// wants the settings protected sets an unlock PIN.
Future<bool> canBeBlocked() async => false;

/// ZyDesk: asked before remote access is switched off while someone is controlling
/// this computer. It may be that very person who clicked, and then nobody is here to
/// switch it on again. True: go ahead.
Future<bool> zyConfirmWhileControlled() async {
  if (stateGlobal.videoConnCount.value == 0) {
    return true;
  }
  final res = await gFFI.dialogManager.show<bool>((setState, close, context) {
    return CustomAlertDialog(
      title: Text(
        translate('Turn off remote access'),
        style: const TextStyle(fontSize: 21),
      ),
      contentBoxConstraints: const BoxConstraints(maxWidth: 420),
      content: Text(translate(
          'This computer is being controlled remotely. If you turn this off, the connection ends at once, and the computer cannot be controlled again until this is turned back on at the computer itself.')),
      actions: [
        dialogButton('Cancel', isOutline: true, onPressed: () => close(false)),
        dialogButton('Turn off', onPressed: () => close(true)),
      ],
      onCancel: () => close(false),
    );
  });
  return res == true;
}
""")

patch(SETTING, "设置 -> 常规：正被远程控制时，暂停“远程服务”先问一句", r"""          () async {
            serviceBtnEnabled.value = false;
            await start_service(serviceStop.value);
""", r"""          () async {
            // ZyDesk: as the switch on the home page.
            if (!serviceStop.value && !await zyConfirmWhileControlled()) {
              return;
            }
            serviceBtnEnabled.value = false;
            await start_service(serviceStop.value);
""")

patch(SETTING, "设置 -> 安全：去掉没有用处了的“允许远程修改配置”", r"""            _OptionCheckBox(context, 'Enable remote configuration modification',
                kOptionAllowRemoteConfigModification,
                enabled: enabled, fakeValue: fakeValue),
""", "")

patch(CMPAGE, "连接提示小窗：聊天栏不再变灰（一）", r"""  final RxBool _sidePageBlock = false.obs;
""", "")
patch(CMPAGE, "连接提示小窗：聊天栏不再变灰（二）", r"""        shouldBeBlocked(_sidePageBlock, null);
""", "")
patch(CMPAGE, "连接提示小窗：聊天栏不再变灰（三）", r"""                                child: allowRemoteCMModification()
                                    ? buildSidePage()
                                    : buildRemoteBlock(
                                        child: buildSidePage(),
                                        block: _sidePageBlock,
                                        mask: true),
""", r"""                                // ZyDesk: not locked or greyed out while this
                                // computer is being controlled.
                                child: buildSidePage(),
""")

patch(RS_TRAY, "右下角图标：记住现在有几个人连着（一）", r"""    #[cfg(windows)]
    let mut last_click = std::time::Instant::now();
""", r"""    #[cfg(windows)]
    let mut last_click = std::time::Instant::now();
    // ZyDesk: for "Quit": how many sessions control this computer right now, whether
    // the question is on the screen, and the answer.
    #[cfg(windows)]
    let (mut zy_sessions, mut zy_asking) = (0, false);
    #[cfg(windows)]
    let (zy_quit_sender, zy_quit_receiver) = std::sync::mpsc::channel::<bool>();
""")
patch(RS_TRAY, "右下角图标：记住现在有几个人连着（二），确认过的“退出”在这里执行", r"""                Data::ControlledSessionCount(count) => {
                    _tray_icon
                        .lock()
                        .unwrap()
                        .as_mut()
                        .map(|t| t.set_tooltip(Some(tooltip(count))));
                }
                _ => {}
            }
        }
""", r"""                Data::ControlledSessionCount(count) => {
                    zy_sessions = count;
                    _tray_icon
                        .lock()
                        .unwrap()
                        .as_mut()
                        .map(|t| t.set_tooltip(Some(tooltip(count))));
                }
                _ => {}
            }
        }

        // ZyDesk: "Quit". Take the icon away first, then pause being controlled and close
        // the windows. The background service stays installed, so no administrator prompt
        // is needed.
        #[cfg(windows)]
        if let Ok(quit) = zy_quit_receiver.try_recv() {
            zy_asking = false;
            if quit {
                let _ = _tray_icon
                    .lock()
                    .unwrap()
                    .as_mut()
                    .map(|t| t.set_visible(false));
                zy_quit();
                *control_flow = ControlFlow::Exit;
            }
        }
""")


# ---------------------------------------------------------------- 9j. 画面流畅（版本 12）
#
# 新文件 src/zy_smooth.rs 和 res/zy_encoder.py 的内容在后面的 NEW_FILES 里；这里是把它们接到
# 原来的代码上。

patch(SC_DXGI, "抓屏：自己的画面副本（一）", r"""    frame_state: FrameState,
    hdr: Option<hdr::HdrToSdr>,
}

impl Capturer {
""", r"""    frame_state: FrameState,
    hdr: Option<hdr::HdrToSdr>,
    // ZyDesk: our own copy of the picture, so that the one lent by Windows goes back at once.
    zy_copy: ComPtr<ID3D11Texture2D>,
    // ZyDesk: the texture behind `surface`, used again for the next picture.
    zy_staging: ComPtr<ID3D11Texture2D>,
    zy_surface_mapped: bool,
    zy_memory: Vec<u8>,
}

impl Capturer {
""")

patch(SC_DXGI, "抓屏：不再从未定义的内存开始", r"""        #[allow(invalid_value)]
        let mut desc = unsafe { mem::MaybeUninit::uninit().assume_init() };
        #[allow(invalid_value)]
        let mut adapter_desc1 = unsafe { mem::MaybeUninit::uninit().assume_init() };
        let mut gdi_capturer = None;
""", r"""        // ZyDesk: these begin as zero, see load_frame.
        let mut desc: DXGI_OUTDUPL_DESC = unsafe { mem::zeroed() };
        let mut adapter_desc1: DXGI_ADAPTER_DESC1 = unsafe { mem::zeroed() };
        let mut gdi_capturer = None;
""")

patch(SC_DXGI, "抓屏：自己的画面副本（二）", r"""            frame_state: FrameState::Idle,
            hdr: None,
        })
""", r"""            frame_state: FrameState::Idle,
            hdr: None,
            zy_copy: ComPtr(ptr::null_mut()),
            zy_staging: ComPtr(ptr::null_mut()),
            zy_surface_mapped: false,
            zy_memory: Vec::new(),
        })
""")

patch(SC_DXGI, "抓屏：只有鼠标动的更新不算一帧；把画面复制到自己的显存里", r"""    unsafe fn load_frame(&mut self, timeout: UINT) -> io::Result<(*const u8, i32)> {
        if self.duplication.0.is_null() {
            return Err(io::ErrorKind::AddrNotAvailable.into());
        }
        let mut frame = ptr::null_mut();
        #[allow(invalid_value)]
        let mut info = mem::MaybeUninit::uninit().assume_init();

        wrap_hresult((*self.duplication.0).AcquireNextFrame(timeout, &mut info, &mut frame))?;
        self.frame_state = FrameState::Acquired;
        let frame = ComPtr(frame);

        if *info.LastPresentTime.QuadPart() == 0 {
            return Err(std::io::ErrorKind::WouldBlock.into());
        }

        #[allow(invalid_value)]
        let mut rect = mem::MaybeUninit::uninit().assume_init();
""", r"""    // ZyDesk: waits for the next picture. News that is only about the mouse pointer brings no
    // picture; it is given back and the waiting goes on, so that moving the mouse does not cost
    // pictures. `counted`: also leave out pictures Windows does not count as new.
    unsafe fn zy_next_picture(
        &mut self,
        timeout: UINT,
        counted: bool,
    ) -> io::Result<ComPtr<IDXGIResource>> {
        let begun = std::time::Instant::now();
        loop {
            let left = (timeout as u128).saturating_sub(begun.elapsed().as_millis()) as UINT;
            let mut frame = ptr::null_mut();
            let mut info: DXGI_OUTDUPL_FRAME_INFO = mem::zeroed();
            wrap_hresult((*self.duplication.0).AcquireNextFrame(left, &mut info, &mut frame))?;
            self.frame_state = FrameState::Acquired;
            let frame = ComPtr(frame);
            if *info.LastPresentTime.QuadPart() != 0 && !(counted && info.AccumulatedFrames == 0) {
                return Ok(frame);
            }
            drop(frame);
            self.release_frame()?;
            if left == 0 {
                return Err(io::ErrorKind::WouldBlock.into());
            }
        }
    }

    // ZyDesk: copies the picture into our own texture. As long as we hold the one lent by Windows,
    // the next picture is not prepared, and whoever holds it a little too long gets every second
    // one only. None: this one has to be used itself.
    unsafe fn zy_keep(&mut self, source: *mut ID3D11Texture2D) -> Option<*mut ID3D11Texture2D> {
        let mut desc: D3D11_TEXTURE2D_DESC = mem::zeroed();
        (*source).GetDesc(&mut desc);
        if desc.MipLevels != 1 || desc.ArraySize != 1 || desc.SampleDesc.Count != 1 {
            return None;
        }
        if !self.zy_copy.is_null() {
            let mut have: D3D11_TEXTURE2D_DESC = mem::zeroed();
            (*self.zy_copy.0).GetDesc(&mut have);
            if (have.Width, have.Height, have.Format) != (desc.Width, desc.Height, desc.Format) {
                self.zy_copy = ComPtr(ptr::null_mut());
            }
        }
        if self.zy_copy.is_null() {
            desc.Usage = D3D11_USAGE_DEFAULT;
            desc.BindFlags = D3D11_BIND_SHADER_RESOURCE | D3D11_BIND_RENDER_TARGET;
            desc.CPUAccessFlags = 0;
            desc.MiscFlags = 0;
            let mut copy = ptr::null_mut();
            let res = (*self.device.0).CreateTexture2D(&desc, ptr::null(), &mut copy);
            if res != S_OK || copy.is_null() {
                return None;
            }
            self.zy_copy = ComPtr(copy);
        }
        (*self.context.0).CopyResource(self.zy_copy.0 as *mut _, source as *mut _);
        Some(self.zy_copy.0)
    }

    unsafe fn load_frame(&mut self, timeout: UINT) -> io::Result<(*const u8, i32)> {
        if self.duplication.0.is_null() {
            return Err(io::ErrorKind::AddrNotAvailable.into());
        }
        let frame = self.zy_next_picture(timeout, false)?;

        // ZyDesk: begins as zero. Beginning with undefined memory allows the compiler to leave out
        // everything that follows, and newer ones do.
        let mut rect: DXGI_MAPPED_RECT = mem::zeroed();
""")

patch(SC_DXGI, "抓屏：读到内存里的画面，读完马上把原来的还给 Windows", r"""            wrap_hresult((*self.duplication.0).MapDesktopSurface(&mut rect))?;
            self.frame_state = FrameState::Mapped;
        } else {
            self.surface = ComPtr(self.ohgodwhat(frame.0)?);
            wrap_hresult((*self.surface.0).Map(&mut rect, DXGI_MAP_READ))?;
            self.frame_state = FrameState::Mapped;
        }
        Ok((rect.pBits, rect.Pitch))
    }

    // copy from GPU memory to system memory
    unsafe fn ohgodwhat(&mut self, frame: *mut IDXGIResource) -> io::Result<*mut IDXGISurface> {
        let mut texture: *mut ID3D11Texture2D = ptr::null_mut();
        (*frame).QueryInterface(
            &IID_ID3D11Texture2D,
            &mut texture as *mut *mut _ as *mut *mut _,
        );
        let texture = ComPtr(texture);

        #[allow(invalid_value)]
        let mut texture_desc = mem::MaybeUninit::uninit().assume_init();
""", r"""            wrap_hresult((*self.duplication.0).MapDesktopSurface(&mut rect))?;
            self.frame_state = FrameState::Mapped;
            // ZyDesk: copied and given back at once here too.
            let rows = match self.display.rotation() {
                DXGI_MODE_ROTATION_ROTATE90 | DXGI_MODE_ROTATION_ROTATE270 => self.width,
                _ => self.height,
            };
            let size = rect.Pitch.max(0) as usize * rows;
            self.zy_memory.resize(size, 0);
            ptr::copy_nonoverlapping(rect.pBits, self.zy_memory.as_mut_ptr(), size);
            rect.pBits = self.zy_memory.as_mut_ptr();
            drop(frame);
            let _ = self.zy_give_back();
        } else {
            self.ohgodwhat(frame.0)?;
            wrap_hresult((*self.surface.0).Map(&mut rect, DXGI_MAP_READ))?;
            self.zy_surface_mapped = true;
            // ZyDesk: the copy is there, so Windows gets its picture back before it is converted
            // and compressed. The copy stays mapped until the next picture.
            drop(frame);
            let _ = self.zy_give_back();
        }
        Ok((rect.pBits, rect.Pitch))
    }

    // copy from GPU memory to system memory
    unsafe fn ohgodwhat(&mut self, frame: *mut IDXGIResource) -> io::Result<()> {
        let mut texture: *mut ID3D11Texture2D = ptr::null_mut();
        (*frame).QueryInterface(
            &IID_ID3D11Texture2D,
            &mut texture as *mut *mut _ as *mut *mut _,
        );
        let texture = ComPtr(texture);

        let mut texture_desc: D3D11_TEXTURE2D_DESC = mem::zeroed();
""")

patch(SC_DXGI, "抓屏：读取用的那块显存重复使用，不再每帧新建（一）", r"""        texture_desc.CPUAccessFlags = D3D11_CPU_ACCESS_READ;
        texture_desc.MiscFlags = 0;

        let mut readable = ptr::null_mut();
""", r"""        texture_desc.CPUAccessFlags = D3D11_CPU_ACCESS_READ;
        texture_desc.MiscFlags = 0;

        // ZyDesk: making a new one for every picture costs time each time.
        if !self.zy_staging.is_null() && !self.surface.is_null() {
            let mut have: D3D11_TEXTURE2D_DESC = mem::zeroed();
            (*self.zy_staging.0).GetDesc(&mut have);
            if (have.Width, have.Height, have.Format)
                == (texture_desc.Width, texture_desc.Height, texture_desc.Format)
            {
                (*self.context.0).CopyResource(self.zy_staging.0 as *mut _, source as *mut _);
                return Ok(());
            }
        }

        let mut readable = ptr::null_mut();
""")

patch(SC_DXGI, "抓屏：读取用的那块显存重复使用，不再每帧新建（二）", r"""        (*self.context.0).CopyResource(readable.0 as *mut _, source as *mut _);

        Ok(surface)
    }
""", r"""        (*self.context.0).CopyResource(readable.0 as *mut _, source as *mut _);

        self.surface = ComPtr(surface);
        self.zy_staging = readable;
        Ok(())
    }
""")

patch(SC_DXGI, "抓屏：等下一帧", r"""            self.release_frame()?;
            let mut frame = ptr::null_mut();
            #[allow(invalid_value)]
            let mut info = mem::MaybeUninit::uninit().assume_init();

            wrap_hresult((*self.duplication.0).AcquireNextFrame(timeout, &mut info, &mut frame))?;
            self.frame_state = FrameState::Acquired;
            let frame = ComPtr(frame);

            if info.AccumulatedFrames == 0 || *info.LastPresentTime.QuadPart() == 0 {
                return Err(std::io::ErrorKind::WouldBlock.into());
            }

            let mut texture: *mut ID3D11Texture2D = ptr::null_mut();
""", r"""            self.release_frame()?;
            let frame = self.zy_next_picture(timeout, true)?;

            let mut texture: *mut ID3D11Texture2D = ptr::null_mut();
""")

patch(SC_DXGI, "抓屏：记住画面是不是 Windows 借给我们的", r"""            let texture = ComPtr(texture);
            self.texture = texture;

            let mut frame_desc: D3D11_TEXTURE2D_DESC = mem::zeroed();
            (*self.texture.0).GetDesc(&mut frame_desc);
            if frame_desc.Format == DXGI_FORMAT_R16G16B16A16_FLOAT {
                let converted = self.tonemap(self.texture.0, &frame_desc)?;
                (*converted).AddRef();
                self.texture = ComPtr(converted);
            }
""", r"""            let texture = ComPtr(texture);
            self.texture = texture;
            // ZyDesk: whether the picture is still the one lent by Windows.
            let mut lent = true;

            let mut frame_desc: D3D11_TEXTURE2D_DESC = mem::zeroed();
            (*self.texture.0).GetDesc(&mut frame_desc);
            if frame_desc.Format == DXGI_FORMAT_R16G16B16A16_FLOAT {
                let converted = self.tonemap(self.texture.0, &frame_desc)?;
                (*converted).AddRef();
                self.texture = ComPtr(converted);
                lent = false;
            }
""")

patch(SC_DXGI, "抓屏：复制好就马上还给 Windows", r"""                            final_texture = self.rotate.texture.0 .0 as *mut c_void;
                            rotation = 0;
                        }
                    }
                }
            }
            Ok((final_texture, rotation))
        }
    }

    fn release_frame(&mut self) -> io::Result<()> {
        if self.duplication.is_null() {
            return Ok(());
        }
        let mut first_error = None;
        // Unmap before ReleaseFrame invalidates the desktop surface; use the same
        // order for staging surfaces. Cleanup advances Mapped -> Acquired -> Idle,
        // while Idle is a no-op. Advance state even on errors to avoid retrying
        // cleanup, but still attempt ReleaseFrame if unmapping fails.
        unsafe {
            if self.frame_state == FrameState::Mapped {
                let result = if self.fastlane {
                    wrap_hresult((*self.duplication.0).UnMapDesktopSurface())
                } else if !self.surface.is_null() {
                    wrap_hresult((*self.surface.0).Unmap())
                } else {
                    Ok(())
                };
                self.frame_state = FrameState::Acquired;
""", r"""                            final_texture = self.rotate.texture.0 .0 as *mut c_void;
                            rotation = 0;
                            lent = false;
                        }
                    }
                }
            }
            if lent {
                if let Some(copy) = self.zy_keep(self.texture.0) {
                    final_texture = copy as *mut c_void;
                    lent = false;
                }
            }
            if !lent {
                // ZyDesk: our own picture now. The orders to copy it are already with the graphics
                // chip, so Windows gets its one back at once and can prepare the next.
                if final_texture != self.texture.0 as *mut c_void {
                    self.texture = ComPtr(ptr::null_mut());
                }
                drop(frame);
                let _ = self.zy_give_back();
            }
            Ok((final_texture, rotation))
        }
    }

    fn release_frame(&mut self) -> io::Result<()> {
        let mut unmapped = Ok(());
        if self.zy_surface_mapped {
            self.zy_surface_mapped = false;
            if !self.surface.is_null() {
                unmapped = wrap_hresult(unsafe { (*self.surface.0).Unmap() });
            }
        }
        unmapped.and(self.zy_give_back())
    }

    // ZyDesk: gives the picture lent by Windows back; our own copies of it stay as they are.
    fn zy_give_back(&mut self) -> io::Result<()> {
        if self.duplication.is_null() {
            return Ok(());
        }
        let mut first_error = None;
        // Unmap before ReleaseFrame invalidates the desktop surface. Cleanup
        // advances Mapped -> Acquired -> Idle, while Idle is a no-op. Advance
        // state even on errors to avoid retrying cleanup, but still attempt
        // ReleaseFrame if unmapping fails.
        unsafe {
            if self.frame_state == FrameState::Mapped {
                let result = if self.fastlane {
                    wrap_hresult((*self.duplication.0).UnMapDesktopSurface())
                } else {
                    Ok(())
                };
                self.frame_state = FrameState::Acquired;
""")

patch(RS_LIB, "新文件：画面流畅", r"""mod zy_relay;
""", r"""mod zy_relay;
mod zy_smooth;
""")

patch(RS_VIDEO, "发送画面：远程期间等待更精确，抓屏的线程稍微优先", r"""fn run(vs: VideoService) -> ResultType<()> {
    let mut _raii = Raii::new(vs.idx, vs.sp.name());
""", r"""fn run(vs: VideoService) -> ResultType<()> {
    let mut _raii = Raii::new(vs.idx, vs.sp.name());
    // ZyDesk: see zy_smooth.rs.
    let _session = crate::zy_smooth::Session::begin();
    let _ahead = crate::zy_smooth::Ahead::begin();
""")

patch(RS_VIDEO, "发送画面：取帧的节奏、每帧的数据量、各步用时", r"""    let (mut second_instant, mut send_counter) = (Instant::now(), 0);

    while sp.ok() {
""", r"""    let (mut second_instant, mut send_counter) = (Instant::now(), 0);
    let mut pace = crate::zy_smooth::Pace::default();
    let mut share = crate::zy_smooth::Share::default();
    let mut meter = crate::zy_smooth::Meter::default();
    let mut part = 1.0;

    while sp.ok() {
""")

patch(RS_VIDEO, "发送画面：帧数多时每帧少用一些数据（一）", r"""        check_uac_switch(c.privacy_mode_id, c._capturer_privacy_mode_id)?;
        check_qos(
""", r"""        check_uac_switch(c.privacy_mode_id, c._capturer_privacy_mode_id)?;
        // Encoders on the processor reckon with the real number of pictures themselves.
        let new_part = if encoder.is_hardware() && encoder.support_changing_quality() {
            share.part()
        } else {
            1.0
        };
        check_qos(
""")

patch(RS_VIDEO, "发送画面：帧数多时每帧少用一些数据（二）", r"""            &mut second_instant,
            &sp.name(),
        )?;
        // On macOS, a refresh here""", r"""            &mut second_instant,
            &sp.name(),
            new_part,
            &mut part,
        )?;
        // On macOS, a refresh here""")

patch(RS_VIDEO, "发送画面：记下画面抓到的时间", r"""            Ok(frame) => {
                repeat_encode_counter = 0;
                if frame.valid() {
                    let screenshot_key""", r"""            Ok(frame) => {
                repeat_encode_counter = 0;
                let captured = Instant::now();
                if frame.valid() {
                    let screenshot_key""")

patch(RS_VIDEO, "发送画面：量一量压缩用了多久，H265 跟不上就换 H264", r"""                    static_refresh.on_frame_encoded(&result);
                    frame_controller.set_send(now, result.send_conn_ids);
                    send_counter += 1;
                }
""", r"""                    static_refresh.on_frame_encoded(&result);
                    frame_controller.set_send(now, result.send_conn_ids);
                    send_counter += 1;
                    let encoded = Instant::now();
                    share.picture(encoded);
                    meter.picture(now, captured, encoded);
                    // ZyDesk: H265 or H264, whichever this computer can keep up with.
                    if encoder.is_hardware() {
                        if let Some(work) = meter.usual_work() {
                            let wanted = VIDEO_QOS.lock().unwrap().fps();
                            if let Some(slow) = crate::zy_smooth::judge(codec_format, wanted, work)
                            {
                                Encoder::set_h265_slow(slow);
                                Encoder::update(scrap::codec::EncodingUpdate::Check);
                            }
                        }
                    }
                }
""")

patch(RS_VIDEO, "发送画面：帧率高时，不要太快就以为抓不到画面", r"""                    if try_gdi > 0 && !c.is_gdi() {
                        if try_gdi > 3 {
""", r"""                    if try_gdi > 0 && !c.is_gdi() {
                        // ZyDesk: at 60 pictures a second three empty rounds are over too soon to
                        // tell that nothing will come.
                        if try_gdi > 3 && start.elapsed().as_millis() > 300 {
""")

patch(RS_VIDEO, "发送画面：画面停住时恢复每帧的数据量", r"""                static_refresh.try_encode(
                    &yuv,
""", r"""                share.still(Instant::now());
                static_refresh.try_encode(
                    &yuv,
""")

patch(RS_VIDEO, "发送画面：量一量交给连接用了多久", r"""        let mut fetched_conn_ids = HashSet::new();
        let timeout_millis = 3_000u64;
""", r"""        let handing = Instant::now();
        let mut fetched_conn_ids = HashSet::new();
        let timeout_millis = 3_000u64;
""")

patch(RS_VIDEO, "发送画面：按约定的时间取下一帧，隔一段时间在日志里写一行", r"""        DISPLAY_CONN_IDS.lock().unwrap().remove(&display_idx);

        let elapsed = now.elapsed();
        // may need to enable frame(timeout)
        log::trace!("{:?} {:?}", time::Instant::now(), elapsed);
        if elapsed < spf {
            std::thread::sleep(spf - elapsed);
        }
    }
""", r"""        DISPLAY_CONN_IDS.lock().unwrap().remove(&display_idx);
        meter.handed(handing.elapsed());
        meter.report((1.0 / spf.as_secs_f32()).round() as _, || {
            format!(
                "{codec_format:?} {capture_width}x{capture_height}, {}, share {part:.2}",
                zy_way(&c, &encoder_cfg)
            )
        });

        // may need to enable frame(timeout)
        log::trace!("{:?} {:?}", time::Instant::now(), now.elapsed());
        pace.wait(now, spf);
    }
""")

patch(RS_VIDEO, "发送画面：帧数多时每帧少用一些数据（三）", r"""    second_instant: &mut Instant,
    name: &str,
) -> ResultType<()> {
    let mut video_qos = VIDEO_QOS.lock().unwrap();
    *spf = video_qos.spf();
    if *ratio != video_qos.ratio() {
        *ratio = video_qos.ratio();
        if encoder.support_changing_quality() {
            allow_err!(encoder.set_quality(*ratio));
            video_qos.store_bitrate(encoder.bitrate());
        } else {
""", r"""    second_instant: &mut Instant,
    name: &str,
    new_part: f32,
    part: &mut f32,
) -> ResultType<()> {
    let mut video_qos = VIDEO_QOS.lock().unwrap();
    *spf = video_qos.spf();
    if *ratio != video_qos.ratio() || *part != new_part {
        *ratio = video_qos.ratio();
        *part = new_part;
        if encoder.support_changing_quality() {
            // ZyDesk: `part` is what one picture may have of the usual amount of data. The rate
            // that goes on the line, and is reckoned with, stays the same.
            allow_err!(encoder.set_quality(*ratio * *part));
            video_qos.store_bitrate((encoder.bitrate() as f32 / *part) as _);
        } else {
""")

patch(RS_VIDEO, "发送画面：日志里写明画面怎么抓、怎么压缩", r"""struct Raii {
    display_idx: usize,
    name: String,
    try_vram: bool,
}
""", r"""// ZyDesk: for the log: how the picture is taken and compressed.
fn zy_way(_c: &CapturerInfo, cfg: &EncoderCfg) -> &'static str {
    #[cfg(windows)]
    if _c.is_gdi() {
        return if matches!(cfg, EncoderCfg::VPX(_) | EncoderCfg::AOM(_)) {
            "gdi and processor"
        } else {
            "gdi and graphics chip"
        };
    }
    match cfg {
        EncoderCfg::VPX(_) | EncoderCfg::AOM(_) => "processor",
        #[cfg(feature = "hwcodec")]
        EncoderCfg::HWRAM(_) => "graphics chip by way of memory",
        #[cfg(feature = "vram")]
        EncoderCfg::VRAM(_) => "graphics chip",
    }
}

struct Raii {
    display_idx: usize,
    name: String,
    try_vram: bool,
}
""")

patch(RS_QOS, "帧率：控制端说出上限之前先按 60（一）", r"""pub const FPS: u32 = 30;
""", r"""pub const FPS: u32 = 30;
// ZyDesk: the limit until the viewer has named one, so that the start is not held up at 30.
const FIRST_LIMIT: u32 = 60;
""")

patch(RS_QOS, "帧率：控制端说出上限之前先按 60（二）", r"""        let mut fps = self.custom_fps.unwrap_or(FPS);
""", r"""        let mut fps = self.custom_fps.unwrap_or(FIRST_LIMIT);
""")

patch(SC_CODEC, "编码选择：记住这台电脑的 H265 太慢（一）", r"""pub const ENCODE_NEED_SWITCH: &'static str = "ENCODE_NEED_SWITCH";
""", r"""// ZyDesk: this computer is too slow with H265, see src/zy_smooth.rs.
static H265_SLOW: AtomicBool = AtomicBool::new(false);

pub const ENCODE_NEED_SWITCH: &'static str = "ENCODE_NEED_SWITCH";
""")

patch(SC_CODEC, "编码选择：记住这台电脑的 H265 太慢（二）", r"""    sync::{Arc, Mutex},
    time::Instant,
};

#[cfg(feature = "hwcodec")]
use crate::hwcodec::*;
""", r"""    sync::{
        atomic::{AtomicBool, Ordering},
        Arc, Mutex,
    },
    time::Instant,
};

#[cfg(feature = "hwcodec")]
use crate::hwcodec::*;
""")

patch(SC_CODEC, "编码选择：H265 太慢时，自动模式用 H264", r"""        if h265_useable {
            auto_codec = CodecFormat::H265;
        }
""", r"""        // ZyDesk: unless H265 has turned out to be too slow on this computer.
        if h265_useable && !(h264_useable && H265_SLOW.load(Ordering::Relaxed)) {
            auto_codec = CodecFormat::H265;
        }
""")

patch(SC_CODEC, "编码选择：由 zy_smooth 告诉它", r"""    #[inline]
    pub fn negotiated_codec() -> CodecFormat {
""", r"""    /// ZyDesk: whether H264 is to be preferred over H265, see src/zy_smooth.rs.
    pub fn set_h265_slow(slow: bool) {
        H265_SLOW.store(slow, Ordering::Relaxed);
    }

    #[inline]
    pub fn negotiated_codec() -> CodecFormat {
""")

patch(RS_CLIENT, "控制端：没有手动设过帧率时用多少", r"""pub const SEC30: Duration = Duration::from_secs(30);
""", r"""pub const SEC30: Duration = Duration::from_secs(30);
/// ZyDesk: pictures a second, unless the user has chosen another number: the first where the
/// remote computer's graphics chip compresses them (H264, H265), the second where its processor
/// has to.
pub const ZY_FPS: (usize, usize) = (60, 30);
// ZyDesk: says that the user has set the frame rate for this computer.
const ZY_FPS_CHOSEN: &str = "zy-fps-chosen";
""")

patch(RS_CLIENT, "控制端：以前版本自动存下的 30 不算手动设的", r"""    pub fn load_config(&self) -> PeerConfig {
        debug_assert!(self.id.len() > 0);
        PeerConfig::load(&self.id)
    }
""", r"""    pub fn load_config(&self) -> PeerConfig {
        debug_assert!(self.id.len() > 0);
        let mut config = PeerConfig::load(&self.id);
        // ZyDesk: the 30 of earlier versions is in there even if the user never chose it.
        const FPS: &str = "custom-fps";
        if !config.options.contains_key(ZY_FPS_CHOSEN)
            && config.options.get(FPS).map_or(false, |fps| fps == "30")
            && config::UserDefaultConfig::load().get(FPS) != "30"
        {
            let fps = ZY_FPS.0.to_string();
            config.options.insert(FPS.to_owned(), fps);
        }
        config
    }
""")

patch(RS_CLIENT, "控制端：自定义画质的默认帧率", r"""                let mut custom_fps = custom_fps.parse().unwrap_or(30);
""", r"""                let mut custom_fps = custom_fps.parse().unwrap_or(ZY_FPS.0 as _);
""")

patch(RS_CLIENT, "控制端：记住用户手动设过帧率", r"""            config
                .options
                .insert("custom-fps".to_owned(), fps.to_string());
            self.save_config(config);
""", r"""            config
                .options
                .insert("custom-fps".to_owned(), fps.to_string());
            config
                .options
                .insert(ZY_FPS_CHOSEN.to_owned(), "Y".to_owned());
            self.save_config(config);
""")

patch(RS_LOOP, "控制端：帧率上限按对方怎么压缩来定", r"""        let mut custom_fps = custom_fps.unwrap_or(30);
        if custom_fps < 5 || custom_fps > 120 {
            custom_fps = 30;
        }
""", r"""        // ZyDesk: see ZY_FPS.
        let usual_fps = match self.video_format {
            CodecFormat::H264 | CodecFormat::H265 => client::ZY_FPS.0,
            _ => client::ZY_FPS.1,
        };
        let mut custom_fps = custom_fps.unwrap_or(usual_fps);
        if custom_fps < 5 || custom_fps > 120 {
            custom_fps = usual_fps;
        }
""")

patch(RS_LOOP, "控制端：对方改用处理器压缩时，马上降低上限", r"""        if last_auto_fps.is_none() || should_decrease || should_increase {
""", r"""        // ZyDesk: the limit is lower now that the remote computer uses its processor.
        let above_limit = last_auto_fps.map_or(false, |fps| fps > custom_fps);
        if last_auto_fps.is_none() || should_decrease || should_increase || above_limit {
""")

patch(RS_SESSION, "控制端：从自定义画质换回别的画质时，帧率回到默认", r"""            if custom_fps.unwrap_or(30) != 30 {
                // non custom quality use 30 fps
                let msg = self.lc.write().unwrap().set_custom_fps(30, false);
                self.send(Data::Message(msg));
            }
""", r"""            if custom_fps.is_some() {
                // ZyDesk: back to the usual frame rate. fps_control() lowers it where the remote
                // computer has to use its processor.
                let mut lc = self.lc.write().unwrap();
                let msg = lc.set_custom_fps(crate::client::ZY_FPS.0 as _, false);
                *lc.custom_fps.lock().unwrap() = None;
                drop(lc);
                self.send(Data::Message(msg));
            }
""")

patch(CONSTS, "自定义画质里的默认帧率（界面）", r"""const double kDefaultFps = 30;
""", r"""const double kDefaultFps = 60;
""")

patch(HBB_CONFIG, "自定义画质里的默认帧率（设置）", r"""            keys::OPTION_CUSTOM_FPS => self.get_num_string(key, 30.0, 5.0, 120.0),
""", r"""            keys::OPTION_CUSTOM_FPS => self.get_num_string(key, 60.0, 5.0, 120.0),
""")

patch(RS_CLIENT, "连接：中继请求没有回音时，6 秒后再问一次", r"""            if let Some(msg_in) =
                crate::get_next_nonkeyexchange_msg(&mut socket, Some(CONNECT_TIMEOUT)).await
            {
                if let Some(rendezvous_message::Union::RelayResponse(rs)) = msg_in.union {
""", r"""            // ZyDesk: the answer takes a second or two. When none comes the request got lost, and
            // asking again soon is better than waiting out the full time each time.
            let patience = if i < 3 { 6_000 } else { CONNECT_TIMEOUT };
            if let Some(msg_in) =
                crate::get_next_nonkeyexchange_msg(&mut socket, Some(patience)).await
            {
                if let Some(rendezvous_message::Union::RelayResponse(rs)) = msg_in.union {
""")

patch(RS_CLIENT, "连接：第一次连接时，直连不再试满 18 秒（一）", r"""                        connect_timeout = CONNECT_TIMEOUT;
                        if direct_failures > 0 {
                            connect_timeout = punch_time_used * 6;
                        }
""", r"""                        connect_timeout = punch_time_used * 6;
                        if direct_failures == 0 {
                            connect_timeout = connect_timeout.max(4_000);
                        }
""")

patch(RS_CLIENT, "连接：第一次连接时，直连不再试满 18 秒（二）", r"""                    let n = if direct_failures > 0 { 3 } else { 6 };
                    connect_timeout = punch_time_used * (n as u64);
                }
""", r"""                    let n = if direct_failures > 0 { 3 } else { 6 };
                    connect_timeout = punch_time_used * (n as u64);
                }
                // ZyDesk: where a direct connection is possible it is there within a second or
                // two. Trying for 18 seconds before using the relay made the first connection to a
                // computer look as if it had failed.
                connect_timeout = connect_timeout.min(6_000);
""")

patch(BUILD_PY, "编译前，先改好显卡编码器的库", r"""    if not skip_cargo:
        system2(f'cargo build --locked --features {features} --lib --release')
        if not os.path.exists("target/release/librustdesk.dll"):
""", r"""    if not skip_cargo:
        # ZyDesk: see the file.
        system2('python3 res/zy_encoder.py')
        system2(f'cargo build --locked --features {features} --lib --release')
        if not os.path.exists("target/release/librustdesk.dll"):
""")


# ---------------------------------------------------------------- 9k. 直连更顺，延迟不突然变高，跨国更顺，滑动不糊，更多网络能直连，解码不再整场降级，大的剪贴板分块发（版本 14 到 21）
#
# 传输的部分在 src/zy_link.rs 和 src/zy_relay.rs 里；线路能传多少、一张画面可以多大、什么时候
# 显示，在 src/zy_smooth.rs 的 Flow、Line 和 Play 里；AV1 的每张画面多清楚，在 src/zy_sharp.rs
# 里；显卡编码器的那一半在 res/zy_encoder.py 里。这里是把它们接到原来的代码上，再加上处理器
# 压缩的 VP9 和 AV1。经过路由器的直连在 src/zy_punch.rs 和 src/zy_router.rs 里。大的剪贴板
# 内容分块发，在 src/zy_parts.rs 里。

patch(RS_QOS, "延迟不突然变高：每个控制端的线路能传多少（一）", r"""    record: bool,
    joined_at: Option<Instant>, // set by on_connection_open; the start-up guard's clock
}
""", r"""    record: bool,
    joined_at: Option<Instant>, // set by on_connection_open; the start-up guard's clock
    line: crate::zy_smooth::Found, // ZyDesk: see zy_line
}
""")

patch(RS_QOS, "延迟不突然变高：每个控制端的线路能传多少（二）", r"""    pub fn record(&self) -> bool {
        self.users.iter().any(|u| u.1.record)
    }
""", r"""    pub fn record(&self) -> bool {
        self.users.iter().any(|u| u.1.record)
    }

    // ZyDesk: what the connection of this viewer has found out about its line, see `Flow` in
    // zy_smooth.rs.
    pub fn zy_line(&mut self, id: i32, line: crate::zy_smooth::Found) {
        if let Some(user) = self.users.get_mut(&id) {
            user.line = line;
        }
    }

    // ZyDesk: the farthest viewer, and the narrowest line. How far is not known before that of
    // everyone is.
    pub fn zy_viewers(&self) -> crate::zy_smooth::Way {
        let far = self.users.values().map(|u| u.delay.rtt_calculator.get_rtt());
        let far = far.reduce(|a, b| Some(a?.max(b?))).flatten();
        let lines: Vec<_> = self.users.values().map(|u| u.line).collect();
        crate::zy_smooth::Way::of(far, &lines, self.displays.len())
    }
""")

patch(SC_CODEC, "整屏变化：告诉编码器一张画面最多可以有多大", r"""static H265_SLOW: AtomicBool = AtomicBool::new(false);
""", r"""static H265_SLOW: AtomicBool = AtomicBool::new(false);
// ZyDesk: whether the size of one picture is limited, see `Line` in src/zy_smooth.rs.
static LIMITED: AtomicBool = AtomicBool::new(true);

#[cfg(feature = "hwcodec")]
extern "C" {
    // In the encoder library, put there by res/zy_encoder.py.
    fn zy_one_picture(ms: std::os::raw::c_int, least: std::os::raw::c_int);
}

pub fn one_picture_limited() -> bool {
    LIMITED.load(Ordering::Relaxed)
}

/// How many bytes the encoder may spend on one picture, but as many ms of its data rate if that is
/// more when it is opened; 0 for no limit. Takes effect with the next encoder, or when the quality of
/// a running one is set.
pub fn limit_one_picture(ms: u32, least: u32) {
    LIMITED.store(ms > 0, Ordering::Relaxed);
    #[cfg(feature = "hwcodec")]
    unsafe {
        zy_one_picture(ms as _, least as _)
    };
    #[cfg(not(feature = "hwcodec"))]
    let _ = least;
}
""")

patch(SC_VPX, "整屏变化：处理器压缩（VP9）不再预看后面的画面，这样它自己就能发现整屏变化", r"""                c.g_error_resilient = VPX_ERROR_RESILIENT_DEFAULT;
""", r"""                c.g_error_resilient = VPX_ERROR_RESILIENT_DEFAULT;
                // ZyDesk: by default it expects to see 25 pictures ahead. As it is made to put each one
                // out at once nothing is gained by that, but it no longer notices when the whole screen
                // changes, and spends as much on that picture as half a second of the line.
                c.g_lag_in_frames = 0;
""")

patch(SC_VPX, "整屏变化：告诉它这是屏幕，不是电影", r"""                    call_vpx!(vpx_codec_control_(
                        &mut ctx,
                        VP9E_SET_TILE_COLUMNS as _,
                        4 as c_int
                    ));
""", r"""                    call_vpx!(vpx_codec_control_(
                        &mut ctx,
                        VP9E_SET_TILE_COLUMNS as _,
                        4 as c_int
                    ));
                    // ZyDesk: windows and text, not a film: above all it finds what was only scrolled.
                    call_vpx!(vpx_codec_control_(
                        &mut ctx,
                        VP9E_SET_TUNE_CONTENT as _,
                        vp9e_tune_content::VP9E_CONTENT_SCREEN as c_int
                    ));
                    // ZyDesk: close by, a big change may take as much data as it likes.
                    call_vpx!(vpx_codec_control_(
                        &mut ctx,
                        VP9E_SET_DISABLE_OVERSHOOT_MAXQ_CBR as _,
                        !crate::codec::one_picture_limited() as c_int
                    ));
""")

patch(SC_VPX, "整屏变化：控制端远近变了，正在用的编码器也跟着变", r"""        c.rc_target_bitrate = Self::bitrate(self.width as _, self.height as _, ratio);
        call_vpx!(vpx_codec_enc_config_set(&mut self.ctx, &c));
        Ok(())
""", r"""        c.rc_target_bitrate = Self::bitrate(self.width as _, self.height as _, ratio);
        call_vpx!(vpx_codec_enc_config_set(&mut self.ctx, &c));
        if self.id == VpxVideoCodecId::VP9 {
            call_vpx!(vpx_codec_control_(
                &mut self.ctx,
                VP9E_SET_DISABLE_OVERSHOOT_MAXQ_CBR as _,
                !crate::codec::one_picture_limited() as c_int
            ));
        }
        Ok(())
""")

patch(RS_REFRESH, "画面变清楚：可以更快（一）", r"""    repeat_failures: usize,
    source_ready: bool,
    #[cfg(all(windows, feature = "vram"))]
    has_texture: bool,
}
""", r"""    repeat_failures: usize,
    source_ready: bool,
    // ZyDesk: how soon the next repeat may follow while a picture that had to be rough is made sharp.
    hurry: Option<Duration>,
    #[cfg(all(windows, feature = "vram"))]
    has_texture: bool,
}
""")

patch(RS_REFRESH, "画面变清楚：可以更快（二）", r"""            source_ready: false,
            #[cfg(all(windows, feature = "vram"))]
            has_texture: false,
        }
    }
""", r"""            source_ready: false,
            hurry: None,
            #[cfg(all(windows, feature = "vram"))]
            has_texture: false,
        }
    }

    pub(super) fn hurry(&mut self, every: Option<Duration>) {
        self.hurry = every;
    }

    /// ZyDesk: whether the last picture can be sent once more.
    pub(super) fn ready(&self) -> bool {
        self.source.is_monitor() && self.source_ready
    }
""")

patch(RS_REFRESH, "画面变清楚：可以更快（三）", r"""                    INITIAL_REPEAT_INTERVAL.max(spf)
                } else {
                    spf
                };
                elapsed < interval
""", r"""                    INITIAL_REPEAT_INTERVAL.max(spf)
                } else {
                    spf
                };
                elapsed < self.hurry.unwrap_or(interval)
""")

patch(RS_REFRESH, "画面变清楚：可以更快（四）", r"""            self.repeat_output_counter += 1;
            self.repeat_failures = 0;
            vf.display = self.display_idx as _;
""", r"""            // ZyDesk: the quick ones make up for what the picture lacked, the usual number follows.
            if self.hurry.is_none() {
                self.repeat_output_counter += 1;
            }
            self.repeat_failures = 0;
            vf.display = self.display_idx as _;
            crate::zy_smooth::note(&vf);
""")

patch(RS_VIDEO, "线路能传多少，就只压缩多少（一）", r"""    let mut quality = video_qos.ratio();
    let record_incoming = config::option2bool(
""", r"""    let mut quality = video_qos.ratio();
    let mut line = crate::zy_smooth::Line::new(video_qos.zy_viewers());
    let (ms, least) = line.one_picture();
    scrap::codec::limit_one_picture(ms, least);
    let record_incoming = config::option2bool(
""")

patch(RS_VIDEO, "线路能传多少，就只压缩多少（二）", r"""    let mut part = 1.0;
""", r"""    let mut part = (1.0, 1.0);
    line.full(encoder.bitrate() as _);
    // ZyDesk: for an encoder that leaves it to us how coarse each picture is, see zy_sharp.rs.
    let by_hand = encoder.zy_by_hand() && vs.source.is_monitor();
    let mut sharp = crate::zy_sharp::Sharp::new(quality);
    let mut still: Option<Instant> = None;
    let mut part_yuv = Vec::new();
""")

patch(RS_VIDEO, "线路能传多少，就只压缩多少（三）", r"""            new_part,
            &mut part,
        )?;
""", r"""            new_part,
            &mut part,
            &mut line,
        )?;
""")

patch(RS_VIDEO, "整屏变化：记下每张画面有多大", r"""                    let encoded = Instant::now();
                    share.picture(encoded);
                    meter.picture(now, captured, encoded);
""", r"""                    let encoded = Instant::now();
                    let bytes = crate::zy_smooth::noted();
                    sharp.made(bytes);
                    line.picture(bytes, encoded);
                    share.picture(encoded);
                    meter.picture(now, captured, encoded);
                    meter.size(bytes);
""")

patch(RS_VIDEO, "整屏变化：先到一张略糊的，线路有空就马上变清楚", r"""                share.still(Instant::now());
                static_refresh.try_encode(
                    &yuv,
                    spf,
                    quality,
                    now,
                    ms,
                    &mut encoder,
                    &mut frame_controller,
                )?;
            }
""", r"""                share.still(Instant::now());
                static_refresh.hurry(line.sharpening().then(|| spf.mul_f32(0.9)));
                let rest = Instant::now();
                let rested = rest.saturating_duration_since(*still.get_or_insert(rest));
                let mut again = None;
                if by_hand {
                    if static_refresh.ready() && line.idle(rest) {
                        let mut seen = ZySeen {
                            encoder: &mut encoder,
                            yuv: &yuv,
                            part: &mut part_yuv,
                        };
                        again = sharp.again(line.room(rest), rested, &mut seen);
                    }
                    static_refresh.hurry(again.map(|_| Duration::ZERO));
                    if let Some(step) = again {
                        allow_err!(encoder.zy_coarse(step, sharp.mends()));
                    }
                }
                // ZyDesk: nobody notices now when AV1 takes over again.
                if matches!(codec_format, CodecFormat::H264 | CodecFormat::H265)
                    && crate::zy_smooth::rested(rested)
                {
                    Encoder::set_av1_first(true);
                    Encoder::update(scrap::codec::EncodingUpdate::Check);
                }
                if again.is_some() || line.idle(Instant::now()) {
                    static_refresh.try_encode(
                        &yuv,
                        spf,
                        quality,
                        now,
                        ms,
                        &mut encoder,
                        &mut frame_controller,
                    )?;
                }
                let bytes = crate::zy_smooth::noted();
                if bytes > 0 {
                    sharp.made(bytes);
                    line.again(bytes, Instant::now());
                    meter.size(bytes);
                }
            }
""")

patch(RS_VIDEO, "整屏变化：线路还没传完，就先不取下一帧", r"""        pace.wait(now, spf);
    }
""", r"""        pace.wait(now, spf);
        line.wait();
    }
""")

patch(RS_VIDEO, "整屏变化：记下画面有多大", r"""            vf.display = display as _;
            let mut msg = Message::new();
            msg.set_video_frame(vf);
            recorder
""", r"""            vf.display = display as _;
            crate::zy_smooth::note(&vf);
            let mut msg = Message::new();
            msg.set_video_frame(vf);
            recorder
""")

patch(RS_VIDEO, "线路能传多少，就只压缩多少（四）", r"""    new_part: f32,
    part: &mut f32,
) -> ResultType<()> {
    let mut video_qos = VIDEO_QOS.lock().unwrap();
    *spf = video_qos.spf();
    if *ratio != video_qos.ratio() || *part != new_part {
        *ratio = video_qos.ratio();
        *part = new_part;
        if encoder.support_changing_quality() {
            // ZyDesk: `part` is what one picture may have of the usual amount of data. The rate
            // that goes on the line, and is reckoned with, stays the same.
            allow_err!(encoder.set_quality(*ratio * *part));
            video_qos.store_bitrate((encoder.bitrate() as f32 / *part) as _);
        } else {
""", r"""    new_part: f32,
    part: &mut (f32, f32),
    line: &mut crate::zy_smooth::Line,
) -> ResultType<()> {
    let mut video_qos = VIDEO_QOS.lock().unwrap();
    *spf = video_qos.spf();
    let limits_changed = line.is(video_qos.zy_viewers(), video_qos.bitrate());
    let new_part = (new_part, line.part());
    if limits_changed {
        let (ms, least) = line.one_picture();
        log::info!("smooth: one picture may have {} kB", if ms > 0 { least / 1000 } else { 0 });
        scrap::codec::limit_one_picture(ms, least);
    }
    let changing = encoder.support_changing_quality();
    if *ratio != video_qos.ratio() || changing && (*part != new_part || limits_changed) {
        *ratio = video_qos.ratio();
        *part = new_part;
        if changing {
            // ZyDesk: the first part is what one picture may have of the usual amount of data. The
            // rate that goes on the line, and is reckoned with, stays the same. The second is what
            // the line leaves of that rate.
            allow_err!(encoder.set_quality(*ratio * part.0 * part.1));
            let usual = encoder.bitrate() as f32 / part.0 / part.1;
            line.full(usual);
            video_qos.store_bitrate((usual * part.1) as _);
        } else {
""")

patch(RS_VIDEO, "线路能传多少，就只压缩多少（五）", r"""                "{codec_format:?} {capture_width}x{capture_height}, {}, share {part:.2}",
                zy_way(&c, &encoder_cfg)
            )
""", r"""                "{codec_format:?} {capture_width}x{capture_height}, {}, share {:.2}, {}{}",
                zy_way(&c, &encoder_cfg),
                part.0,
                line.describe(),
                if by_hand { sharp.describe() } else { String::new() }
            )
""")

patch(RS_VIDEO, "画面节奏：每张画面带上真正抓到它的时间（一）", r"""        let ms = (time.as_secs() * 1000 + time.subsec_millis() as u64) as i64;
        let res = match c.frame(spf) {
            Ok(frame) => {
                repeat_encode_counter = 0;
                let captured = Instant::now();
""", r"""        let ms = (time.as_secs() * 1000 + time.subsec_millis() as u64) as i64;
        // ZyDesk: the viewer shows the pictures at the pace of these times, so they have to tell when
        // the picture was there, not when waiting for it began.
        let ms = ms.max(last_ms + 1);
        let res = match c.frame(spf) {
            Ok(frame) => {
                repeat_encode_counter = 0;
                let captured = Instant::now();
                let ms = ms.max((captured - start).as_millis() as i64);
                last_ms = ms;
""")

patch(RS_VIDEO, "画面节奏：每张画面带上真正抓到它的时间（二）", r"""    let mut quality = video_qos.ratio();
    let mut line = crate::zy_smooth::Line::new(video_qos.zy_viewers());
""", r"""    let mut quality = video_qos.ratio();
    let mut last_ms = -1i64;
    let mut line = crate::zy_smooth::Line::new(video_qos.zy_viewers());
""")

patch(RS_CLIENT, "画面节奏：控制端也要能准确地等几毫秒", r"""        #[cfg(windows)]
        sync_cpu_usage();
        get_hwcodec_config();
        let mut video_handler = None;
""", r"""        #[cfg(windows)]
        sync_cpu_usage();
        get_hwcodec_config();
        // ZyDesk: see `Play`; waits of a few milliseconds, here and in zy_link.rs, need the other.
        let _short_waits = crate::zy_smooth::Session::begin();
        let mut play = crate::zy_smooth::Play::default();
        let mut video_handler = None;
""")

patch(RS_CLIENT, "画面节奏：按抓到画面的时间间隔来显示（一）", r"""                            let format_changed = handler.decoder.format() != format;
                            match handler.handle_frame(vf, &mut pixelbuffer, &mut tmp_chroma) {
                                Ok(true) => {
                                    video_callback(
""", r"""                            let format_changed = handler.decoder.format() != format;
                            let taken = crate::zy_smooth::taken(&vf);
                            match handler.handle_frame(vf, &mut pixelbuffer, &mut tmp_chroma) {
                                Ok(true) => {
                                    let decoded = start.elapsed();
                                    let waiting = video_queue.read().unwrap().len();
                                    play.wait(taken, waiting);
                                    let start = std::time::Instant::now();
                                    video_callback(
""")

patch(RS_CLIENT, "画面节奏：按抓到画面的时间间隔来显示（二）", r"""                                        &fps,
                                        format_changed,
                                        start.elapsed(),
                                        &mut count,
""", r"""                                        &fps,
                                        format_changed,
                                        decoded + start.elapsed(),
                                        &mut count,
""")

patch(RS_CONN, "延迟不突然变高：每个控制端各记各的（一）", r"""    last_test_delay: Option<Instant>,
    network_delay: u32,
""", r"""    last_test_delay: Option<Instant>,
    network_delay: u32,
    // ZyDesk: see zy_smooth.rs.
    zy_flow: crate::zy_smooth::Flow,
""")

patch(RS_CONN, "延迟不突然变高：每个控制端各记各的（二）", r"""            last_test_delay: None,
            network_delay: 0,
""", r"""            last_test_delay: None,
            network_delay: 0,
            zy_flow: Default::default(),
""")

patch(RS_CONN, "延迟不突然变高：前面的还没到，就先不取下一张", r"""                    if !conn.video_ack_required {
                        if let Some(message::Union::VideoFrame(vf)) = &value.union {
                            video_service::notify_video_frame_fetched(vf.display as usize, id, Some(instant.into()));
                        }
                    }
                    if let Err(err) = conn.stream.send(&value as &Message).await {
                        conn.on_close(&err.to_string(), true).await;
                        break;
                    }
                },
""", r"""                    let size = value.compute_size() as usize;
                    let question = conn.zy_flow.before(size);
                    conn.zy_ask(question).await;
                    if !conn.video_ack_required {
                        if let Some(message::Union::VideoFrame(vf)) = &value.union {
                            // ZyDesk: once this is said, the next picture is taken.
                            if conn.zy_flow.full() {
                                conn.zy_flow.hold(vf.display as usize);
                            } else {
                                video_service::notify_video_frame_fetched(vf.display as usize, id, Some(instant.into()));
                            }
                        }
                    }
                    if let Err(err) = conn.stream.send(&value as &Message).await {
                        conn.on_close(&err.to_string(), true).await;
                        break;
                    }
                    let question = conn.zy_flow.after(size);
                    conn.zy_ask(question).await;
                },
""")

patch(RS_CONN, "延迟不突然变高：别的数据也占用线路（一）", r"""                    let msg: &Message = &msg;
                    if let Err(err) = conn.stream.send(msg).await {
""", r"""                    let msg: &Message = &msg;
                    conn.zy_flow.passed(msg.compute_size() as _);
                    if let Err(err) = conn.stream.send(msg).await {
""")

patch(RS_CONN, "延迟不突然变高：别的数据也占用线路（三）", r"""                        ipc::Data::RawMessage(bytes) => {
                            allow_err!(conn.stream.send_raw(bytes).await);
""", r"""                        ipc::Data::RawMessage(bytes) => {
                            conn.zy_flow.passed(bytes.len());
                            allow_err!(conn.stream.send_raw(bytes).await);
""")

patch(RS_CONN, "延迟不突然变高：别的数据也占用线路（四）", r"""                                    allow_err!(conn.stream.send(&clip_2_msg(clip)).await);
""", r"""                                    let msg = clip_2_msg(clip);
                                    conn.zy_flow.passed(msg.compute_size() as _);
                                    allow_err!(conn.stream.send(&msg).await);
""")

patch(RS_CONN, "延迟不突然变高：别的数据也占用线路（二）", r"""    #[inline]
    async fn send(&mut self, msg: Message) {
        allow_err!(self.stream.send(&msg).await);
    }
""", r"""    #[inline]
    async fn send(&mut self, msg: Message) {
        self.zy_flow.passed(msg.compute_size() as _);
        allow_err!(self.stream.send(&msg).await);
    }

    // ZyDesk: a question for zy_smooth.rs. The viewer sends it back at once; an older version of it
    // shows the other two numbers, so they have to be right.
    async fn zy_ask(&mut self, question: Option<i64>) {
        if let Some(time) = question {
            let mut msg_out = Message::new();
            msg_out.set_test_delay(TestDelay {
                time,
                last_delay: self.network_delay,
                target_bitrate: video_service::VIDEO_QOS.lock().unwrap().bitrate(),
                ..Default::default()
            });
            self.send(msg_out).await;
        }
    }

    // ZyDesk: the next picture of these displays can be taken.
    fn zy_go_on(&self, displays: Vec<usize>) {
        for display in displays {
            video_service::notify_video_frame_fetched(display, self.inner.id(), None);
        }
    }
""")

patch(RS_CONN, "延迟不突然变高：等不到回音也不会一直停着", r"""                _ = test_delay_timer.tick() => {
""", r"""                _ = test_delay_timer.tick() => {
                    if let Some(displays) = conn.zy_flow.overdue() {
                        conn.zy_go_on(displays);
                    }
""")

patch(RS_CONN, "延迟不突然变高：控制端收到了，接着取下一张", r"""        } else if let Some(message::Union::TestDelay(t)) = msg.union {
            if t.from_client {
""", r"""        } else if let Some(message::Union::TestDelay(t)) = msg.union {
            if t.time < 0 && !t.from_client {
                // ZyDesk: the answer to one of its own questions.
                let displays = self.zy_flow.answered(t.time);
                self.zy_go_on(displays);
                video_service::VIDEO_QOS
                    .lock()
                    .unwrap()
                    .zy_line(self.inner.id(), self.zy_flow.found());
            } else if t.from_client {
""")

patch(RS_SESSION, "延迟不突然变高：软件自己的提问不用刷新画质信息", r"""        if !t.from_client {
            self.update_quality_status(QualityStatus {
                delay: Some(t.last_delay as _),
                target_bitrate: Some(t.target_bitrate as _),
                ..Default::default()
            });
            handle_test_delay(t, peer).await;
        }
""", r"""        if !t.from_client {
            // ZyDesk: those below zero come many times a second, see `Flow` in zy_smooth.rs.
            if t.time >= 0 {
                self.update_quality_status(QualityStatus {
                    delay: Some(t.last_delay as _),
                    target_bitrate: Some(t.target_bitrate as _),
                    ..Default::default()
                });
            }
            handle_test_delay(t, peer).await;
        }
""")

patch(SC_AOM, "AV1：每张画面多清楚由程序决定", r"""pub struct AomEncoder {
    ctx: aom_codec_ctx_t,
    width: usize,
    height: usize,
    i444: bool,
    yuvfmt: EncodeYuvFormat,
}
""", r"""pub struct AomEncoder {
    ctx: aom_codec_ctx_t,
    width: usize,
    height: usize,
    i444: bool,
    yuvfmt: EncodeYuvFormat,
    // ZyDesk: how coarse the pictures are, once that is decided picture by picture (zy_sharp.rs).
    coarse: Option<u32>,
}
""")

patch(SC_AOM, "AV1：最快的一档", r"""        } else {
            10
        }
    }
""", r"""        } else {
            // ZyDesk: with 10 a page of smooth colors, like most wallpapers, takes four times as
            // many bytes as with 11 when it appears. For everything else they are the same.
            11
        }
    }
""")

patch(SC_AOM, "AV1：线程数", r"""        c.g_threads = codec_thread_num(64) as _;
        c.g_timebase.num = 1;
""", r"""        c.g_threads = crate::codec::zy_av1_threads() as _;
        c.g_timebase.num = 1;
""")

patch(SC_AOM, "AV1：还原时的线程数", r"""            threads: codec_thread_num(64) as _,
            w: 0,
""", r"""            threads: crate::codec::zy_av1_threads() as _,
            w: 0,
""")

patch(SC_AOM, "AV1：不再用的名字", r"""use crate::codec::{base_bitrate, codec_thread_num};
""", r"""use crate::codec::base_bitrate;
""")

patch(SC_AOM, "AV1：新的编码器", r"""                    i444,
                    yuvfmt: Self::get_yuvfmt(config.width, config.height, i444),
                })
            }
            _ => Err(anyhow!("encoder type mismatch")),
""", r"""                    i444,
                    yuvfmt: Self::get_yuvfmt(config.width, config.height, i444),
                    coarse: None,
                })
            }
            _ => Err(anyhow!("encoder type mismatch")),
""")

patch(SC_AOM, "AV1：拿观众看到的画面和屏幕对比", r"""impl AomEncoder {
    pub fn encode<'a>(&'a mut self, ms: i64, data: &[u8]""", r"""// ZyDesk: see `BAND` in src/zy_sharp.rs.
const ZY_BAND: usize = 64;

/// ZyDesk: the brightness or one of the two colors: what it has made of the last picture, which is
/// what the viewer sees, and what is there.
struct ZyPlane<'a> {
    there: &'a [u8],
    there_stride: usize,
    yuv: &'a [u8],
    start: usize,
    stride: usize,
    width: usize,
    height: usize,
    /// So many points of the screen are one of these, in each direction.
    part: usize,
}

impl ZyPlane<'_> {
    fn line(&self, y: usize) -> (&[u8], &[u8]) {
        (
            &self.there[y * self.there_stride..][..self.width],
            &self.yuv[self.start + y * self.stride..][..self.width],
        )
    }

    /// Which places of 8x8 points are off by more than so many steps on average: what is only coarse
    /// is as often too bright as too dark.
    fn off(&self, limit: f32) -> Vec<bool> {
        let across = self.width.div_ceil(8);
        let mut places = Vec::with_capacity(across * self.height.div_ceil(8));
        let mut off = vec![0i32; across];
        for top in (0..self.height).step_by(8) {
            off.fill(0);
            for y in top..(top + 8).min(self.height) {
                let (there, here) = self.line(y);
                for ((off, a), b) in off.iter_mut().zip(there.chunks(8)).zip(here.chunks(8)) {
                    *off += a.iter().zip(b).map(|(a, b)| *a as i32 - *b as i32).sum::<i32>();
                }
            }
            places.extend(off.iter().map(|off| off.abs() as f32 > limit * 64.0));
        }
        places
    }
}

impl AomEncoder {
    fn zy_planes<'a>(&'a mut self, yuv: &'a [u8]) -> Option<Vec<ZyPlane<'a>>> {
        let made = unsafe { aom_codec_get_preview_frame(&mut self.ctx).as_ref()? };
        if made.bit_depth != 8
            || made.fmt as u32 & AOM_IMG_FMT_HIGHBITDEPTH != 0
            || (made.d_w as usize, made.d_h as usize) != (self.width, self.height)
        {
            return None;
        }
        let starts = [0, self.yuvfmt.u, self.yuvfmt.v];
        let mut planes = vec![];
        for (i, start) in starts.iter().copied().enumerate() {
            let part = if i == 0 || self.i444 { 1 } else { 2 };
            let (width, height) = (self.width.div_ceil(part), self.height.div_ceil(part));
            let (there_stride, stride) = (made.stride[i] as usize, self.yuvfmt.stride[i]);
            if made.planes[i].is_null() || yuv.len() < start + stride * height {
                return None;
            }
            let bytes = there_stride * (height - 1) + width;
            planes.push(ZyPlane {
                there: unsafe { std::slice::from_raw_parts(made.planes[i], bytes) },
                there_stride,
                yuv,
                start,
                stride,
                width,
                height,
                part,
            });
        }
        Some(planes)
    }
}

impl AomEncoder {
    pub fn encode<'a>(&'a mut self, ms: i64, data: &[u8]""")

patch(SC_AOM, "AV1：改码率", r"""        let mut c = unsafe { *self.ctx.config.enc.to_owned() };
        let (q_min, q_max) = Self::calc_q_values(ratio);
        c.rc_min_quantizer = q_min;
        c.rc_max_quantizer = q_max;
        c.rc_target_bitrate = Self::bitrate(self.width as _, self.height as _, ratio);
        call_aom!(aom_codec_enc_config_set(&mut self.ctx, &c));
        Ok(())
    }
""", r"""        let mut c = unsafe { *self.ctx.config.enc.to_owned() };
        let (q_min, q_max) = Self::calc_q_values(ratio);
        c.rc_min_quantizer = self.coarse.unwrap_or(q_min);
        c.rc_max_quantizer = self.coarse.unwrap_or(q_max);
        c.rc_target_bitrate = Self::bitrate(self.width as _, self.height as _, ratio);
        call_aom!(aom_codec_enc_config_set(&mut self.ctx, &c));
        Ok(())
    }

    fn zy_by_hand(&self) -> bool {
        true
    }

    fn zy_coarse(&mut self, step: u32, mend: bool) -> ResultType<()> {
        if mend {
            // It passes over every block of 64x64 points where nothing has changed and that is only a
            // little off on average. A map in which every place matters makes it look closely, for
            // one picture.
            let (rows, cols) = (self.height.div_ceil(16), self.width.div_ceil(16));
            let mut places = vec![1u8; rows * cols];
            let mut map = aom_active_map {
                active_map: places.as_mut_ptr(),
                rows: rows as _,
                cols: cols as _,
            };
            call_aom_allow_err!(aom_codec_control(
                &mut self.ctx,
                aome_enc_control_id::AOME_SET_ACTIVEMAP as i32,
                &mut map as *mut aom_active_map
            ));
        }
        if self.coarse == Some(step) {
            return Ok(());
        }
        if self.coarse.is_none() {
            // It makes parts of the picture finer than it is told, a few at a time. That is not
            // needed any more, and every picture of a screen that rests costs something because of it.
            call_aom_allow_err!(aom_codec_control(
                &mut self.ctx,
                aome_enc_control_id::AV1E_SET_AQ_MODE as i32,
                0
            ));
        }
        let mut c = unsafe { *self.ctx.config.enc.to_owned() };
        c.rc_min_quantizer = step;
        c.rc_max_quantizer = step;
        call_aom!(aom_codec_enc_config_set(&mut self.ctx, &c));
        self.coarse = Some(step);
        Ok(())
    }

    fn zy_need(&mut self, yuv: &[u8], natural: f32) -> Vec<f32> {
        let Some(planes) = self.zy_planes(yuv) else {
            return vec![];
        };
        // How much there is to do shows in the brightness, the color takes little.
        let light = &planes[0];
        let across = light.width.div_ceil(8);
        let mut bands = vec![];
        let mut off = vec![0u32; across];
        for band in (0..light.height).step_by(ZY_BAND) {
            let mut need = 0.0;
            for top in (band..(band + ZY_BAND).min(light.height)).step_by(8) {
                off.fill(0);
                for y in top..(top + 8).min(light.height) {
                    let (there, here) = light.line(y);
                    for ((off, a), b) in off.iter_mut().zip(there.chunks(8)).zip(here.chunks(8)) {
                        *off += a.iter().zip(b).map(|(a, b)| a.abs_diff(*b) as u32).sum::<u32>();
                    }
                }
                for more in off.iter().map(|off| *off as f32 / 64.0 - natural) {
                    need += (1.0 + more.max(0.0) / 4.0).log2();
                }
            }
            bands.push(need);
        }
        bands
    }

    fn zy_bands(&mut self, yuv: &[u8], bands: &[bool], part: &mut Vec<u8>) {
        part.clear();
        part.extend_from_slice(yuv);
        let Some(planes) = self.zy_planes(yuv).filter(|_| !bands.is_empty()) else {
            return;
        };
        for plane in &planes {
            for y in 0..plane.height {
                if bands.get(y * plane.part / ZY_BAND) != Some(&true) {
                    let at = plane.start + y * plane.stride;
                    part[at..at + plane.width].copy_from_slice(plane.line(y).0);
                }
            }
        }
    }

    fn zy_left_out(&mut self, yuv: &[u8], limit: f32, part: &mut Vec<u8>) -> usize {
        let Some(planes) = self.zy_planes(yuv) else {
            return 0;
        };
        // The color can be off by more without that anybody sees it.
        let limit = |plane: &ZyPlane| if plane.start == 0 { limit } else { limit * 1.25 };
        let off: Vec<_> = planes.iter().map(|plane| plane.off(limit(plane))).collect();
        let places = off.iter().flatten().filter(|off| **off).count();
        if places == 0 {
            return 0;
        }
        part.clear();
        part.extend_from_slice(yuv);
        for (plane, off) in planes.iter().zip(&off) {
            for y in 0..plane.height {
                let row = &off[y / 8 * plane.width.div_ceil(8)..];
                let here = &mut part[plane.start + y * plane.stride..][..plane.width];
                let there = plane.line(y).0.chunks(8);
                for ((here, there), off) in here.chunks_mut(8).zip(there).zip(row) {
                    if !off {
                        here.copy_from_slice(there);
                    } else if plane.start == 0 {
                        // Two areas of one color that change places are nothing new for it, if one
                        // gets as much brighter as the other one gets darker. One step brighter:
                        // nobody sees that, but now it is something new.
                        here.iter_mut().for_each(|point| *point = point.saturating_add(1));
                    }
                }
            }
        }
        places
    }
""")

patch(SC_CODEC, "编码器：画面多清楚由程序决定", r"""    fn is_hardware(&self) -> bool;

    fn disable(&self);
}
""", r"""    fn is_hardware(&self) -> bool;

    fn disable(&self);

    /// ZyDesk: whether it leaves it to us how coarse each picture is, see src/zy_sharp.rs.
    fn zy_by_hand(&self) -> bool {
        false
    }

    /// ZyDesk: how coarse the next pictures are to be, from 0 to 63. `mend`: the next one is also to
    /// make up for what those before have lost.
    fn zy_coarse(&mut self, _step: u32, _mend: bool) -> ResultType<()> {
        Ok(())
    }

    // ZyDesk: for `Seen` in src/zy_sharp.rs. `yuv` is what is there, `part` the picture that is
    // prepared.
    fn zy_need(&mut self, _yuv: &[u8], _natural: f32) -> Vec<f32> {
        vec![]
    }

    fn zy_bands(&mut self, _yuv: &[u8], _bands: &[bool], _part: &mut Vec<u8>) {}

    fn zy_left_out(&mut self, _yuv: &[u8], _limit: f32, _part: &mut Vec<u8>) -> usize {
        0
    }
}
""")

patch(SC_CODEC, "AV1：线程数怎么定", r"""fn disable_av1() -> bool {
""", r"""/// ZyDesk: whether AV1 is worth trying. How quick it really is shows as soon as it is used.
fn zy_strong_processor() -> bool {
    lazy_static::lazy_static! {
        static ref STRONG: bool = {
            let mut system = System::new();
            system.refresh_memory();
            num_cpus::get() >= 4 && system.total_memory() > 4 * 1024 * 1024 * 1024
        };
    }
    *STRONG
}

/// ZyDesk: how many threads AV1 gets. More than four gain next to nothing for one screen. The usual
/// rule gives a computer with little free memory a single one, but these take next to none.
pub fn zy_av1_threads() -> usize {
    codec_thread_num(4).max(num_cpus::get() / 2).clamp(1, 4)
}

fn disable_av1() -> bool {
""")

patch(SC_CODEC, "AV1 排在显卡前面（一）", r"""static H265_SLOW: AtomicBool = AtomicBool::new(false);
""", r"""static H265_SLOW: AtomicBool = AtomicBool::new(false);
// ZyDesk: AV1 on the processor comes before what the graphics chip has, see src/zy_sharp.rs.
static AV1_FIRST: AtomicBool = AtomicBool::new(true);
// ZyDesk: whether it is quick enough here, tried once. Earlier versions kept that under another name,
// but there it was slower.
const ZY_AV1_TEST: &str = "zy-av1-test";
""")

patch(SC_CODEC, "AV1：测速结果记在自己的名字下", r"""        let av1_test = Config::get_option(base::config::keys::OPTION_AV1_TEST) != "N";
""", r"""        let av1_test = Config::get_option(ZY_AV1_TEST) != "N";
""")

patch(SC_CODEC, "AV1：测速结果记在自己的名字下（二）", r"""    use base::config::keys::OPTION_AV1_TEST;
    use hbb_common::rand::Rng;
    use std::{sync::Once, time::Duration};

    if disable_av1() || !Config::get_option(OPTION_AV1_TEST).is_empty() {
""", r"""    use hbb_common::rand::Rng;
    use std::{sync::Once, time::Duration};

    if disable_av1() || !Config::get_option(ZY_AV1_TEST).is_empty() {
""")

patch(SC_CODEC, "AV1：测速时电脑正忙也不误判", r"""            let non_key_frame_time = non_key_frame_time_sum / (frame_count - 1);
""", r"""            log::info!("av1: {:?} on average", non_key_frame_time_sum / (frame_count - 1));
            // ZyDesk: right after the computer has started it is busy with other things.
            let non_key_frame_time = quickest;
""")

patch(SC_CODEC, "AV1：测速时电脑正忙也不误判（二）", r"""            let mut non_key_frame_time_sum = Duration::ZERO;
""", r"""            let mut non_key_frame_time_sum = Duration::ZERO;
            let mut quickest = Duration::MAX;
""")

patch(SC_CODEC, "AV1：测速时电脑正忙也不误判（三）", r"""                    non_key_frame_time_sum += start.elapsed();
""", r"""                    non_key_frame_time_sum += start.elapsed();
                    quickest = quickest.min(start.elapsed());
""")

patch(SC_CODEC, "AV1：测速时电脑正忙也不误判（四）", r"""            key_frame_time < Duration::from_millis(90)
                && non_key_frame_time < Duration::from_millis(30)
""", r"""            // ZyDesk: if one of the others is that quick, it was busy during the first one.
            (key_frame_time < Duration::from_millis(90)
                || non_key_frame_time < Duration::from_millis(15))
                && non_key_frame_time < Duration::from_millis(30)
""")

patch(SC_CODEC, "AV1：测速结果记在自己的名字下（三）", r"""            Config::set_option(
                OPTION_AV1_TEST.to_string(),
""", r"""            Config::set_option(
                ZY_AV1_TEST.to_string(),
""")

patch(SC_CODEC, "AV1：测速一次不过，过两分钟再测一次", r"""        std::thread::spawn(move || {
            let v = f();
            Config::set_option(
                ZY_AV1_TEST.to_string(),
""", r"""        std::thread::spawn(move || {
            // ZyDesk: once more after a while before it counts as too slow for good.
            let v = f() || {
                std::thread::sleep(Duration::from_secs(120));
                f()
            };
            Config::set_option(
                ZY_AV1_TEST.to_string(),
""")

patch(SC_CODEC, "AV1 排在显卡前面（二）", r"""            auto_codec = CodecFormat::H265;
        }
""", r"""            auto_codec = CodecFormat::H265;
        }
        // ZyDesk: windows and text take a fraction of the data with it.
        if av1_useable && av1_test && AV1_FIRST.load(Ordering::Relaxed) && zy_strong_processor() {
            auto_codec = CodecFormat::AV1;
        }
""")

patch(SC_CODEC, "AV1 排在显卡前面（三）", r"""    pub fn set_h265_slow(slow: bool) {
        H265_SLOW.store(slow, Ordering::Relaxed);
    }
""", r"""    pub fn set_h265_slow(slow: bool) {
        H265_SLOW.store(slow, Ordering::Relaxed);
    }

    /// ZyDesk: whether there is a graphics chip that can take over.
    pub fn has_chip() -> bool {
        Self::usable_encoding().map_or(false, |usable| usable.h264 || usable.h265)
    }

    /// ZyDesk: whether AV1 is to be preferred over H265 and H264, see `Turn` in src/zy_smooth.rs.
    pub fn set_av1_first(first: bool) {
        AV1_FIRST.store(first, Ordering::Relaxed);
    }
""")

patch(RS_VIDEO, "AV1：每张画面多清楚由程序决定（一）", r"""                    let frame = frame.to(encoder.yuvfmt(), &mut yuv, &mut mid_data)?;
                    static_refresh.on_frame(&frame);
""", r"""                    let mut frame = frame.to(encoder.yuvfmt(), &mut yuv, &mut mid_data)?;
                    static_refresh.on_frame(&frame);
                    let quiet = still.take().map_or(Duration::ZERO, |since| {
                        captured.saturating_duration_since(since)
                    });
                    if let (true, EncodeInput::YUV(yuv)) = (by_hand, &frame) {
                        let fmt = encoder.yuvfmt();
                        sharp.quality(quality);
                        sharp.rested(quiet);
                        let step = sharp.next(
                            yuv,
                            fmt.stride[0],
                            capture_width,
                            capture_height,
                            line.room(captured),
                            captured,
                        );
                        allow_err!(encoder.zy_coarse(step, sharp.mends()));
                        if sharp.soft() {
                            let starts = [0, fmt.u, fmt.v];
                            let planes = [0, 1, 2].map(|i| (starts[i], fmt.stride[i]));
                            let part = if fmt.pixfmt == scrap::Pixfmt::I444 { 1 } else { 2 };
                            sharp.soften(yuv, planes, part, &mut part_yuv);
                            frame = EncodeInput::YUV(&part_yuv);
                        }
                    }
""")

patch(RS_VIDEO, "AV1：处理器跟不上时换显卡", r"""                                Encoder::set_h265_slow(slow);
                                Encoder::update(scrap::codec::EncodingUpdate::Check);
                            }
                        }
                    }
""", r"""                                Encoder::set_h265_slow(slow);
                                Encoder::update(scrap::codec::EncodingUpdate::Check);
                            }
                        }
                    } else if codec_format == CodecFormat::AV1 {
                        if sharp.soft() {
                            meter.unusual();
                        }
                        if let Some(work) = meter.usual_work() {
                            let wanted = VIDEO_QOS.lock().unwrap().fps();
                            if Encoder::has_chip()
                                && crate::zy_smooth::too_slow(wanted, work, line.narrow())
                            {
                                Encoder::set_av1_first(false);
                                Encoder::update(scrap::codec::EncodingUpdate::Check);
                            }
                        }
                        if sharp.filming(Duration::from_secs(3), encoded)
                            && !line.narrow()
                            && Encoder::has_chip()
                        {
                            crate::zy_smooth::film();
                            Encoder::set_av1_first(false);
                            Encoder::update(scrap::codec::EncodingUpdate::Check);
                        }
                    }
""")

patch(RS_VIDEO, "AV1：停下来以后分段补清楚（一）", r"""                    static_refresh.try_encode(
                        &yuv,
""", r"""                    static_refresh.try_encode(
                        if again.is_some() { &part_yuv } else { &yuv },
""")

patch(RS_VIDEO, "AV1：停下来以后分段补清楚（二）", r"""// ZyDesk: for the log: how the picture is taken and compressed.
""", r"""/// ZyDesk: what the viewer has on the screen, compared with what is there, see zy_sharp.rs.
struct ZySeen<'a> {
    encoder: &'a mut Encoder,
    yuv: &'a [u8],
    part: &'a mut Vec<u8>,
}

impl crate::zy_sharp::Seen for ZySeen<'_> {
    fn need(&mut self, natural: f32) -> Vec<f32> {
        self.encoder.zy_need(self.yuv, natural)
    }

    fn bands(&mut self, bands: &[bool]) {
        self.encoder.zy_bands(self.yuv, bands, self.part)
    }

    fn left_out(&mut self, limit: f32) -> usize {
        self.encoder.zy_left_out(self.yuv, limit, self.part)
    }
}

// ZyDesk: for the log: how the picture is taken and compressed.
""")

patch(RS_REFRESH, "AV1：停下来以后也变清楚（一）", r"""            || self.codec_format == CodecFormat::AV1
            || !self.source_ready
""", r"""            // ZyDesk: with AV1 only what had to be coarse, see zy_sharp.rs.
            || (self.codec_format == CodecFormat::AV1 && self.hurry.is_none())
            || !self.source_ready
""")

patch(RS_REFRESH, "AV1：停下来以后也变清楚（二）", r"""            || self.repeat_output_counter >= self.repeat_output_limit
""", r"""            || (self.repeat_output_counter >= self.repeat_output_limit
                && self.codec_format != CodecFormat::AV1)
""")

patch(RS_CLIENT, "控制端：AV1 也用 60 帧", r"""/// ZyDesk: pictures a second, unless the user has chosen another number: the first where the
/// remote computer's graphics chip compresses them (H264, H265), the second where its processor
/// has to.
""", r"""/// ZyDesk: pictures a second, unless the user has chosen another number: the first where the
/// remote computer's graphics chip compresses them (H264, H265) or its processor is quick enough
/// for AV1, the second where it has to do with something else.
""")

patch(RS_LOOP, "控制端：AV1 的帧率上限", r"""            CodecFormat::H264 | CodecFormat::H265 => client::ZY_FPS.0,
""", r"""            CodecFormat::H264 | CodecFormat::H265 | CodecFormat::AV1 => client::ZY_FPS.0,
""")

patch(RS_LIB, "新文件：画面有多清楚", r"""mod zy_relay;
mod zy_smooth;
""", r"""mod zy_relay;
mod zy_sharp;
mod zy_smooth;
""")

patch(HBB_UDP, "直连：在自己的网络里找路由器用的接口", r"""impl FramedSocket {
    pub async fn new<T: ToSocketAddrs>(addr: T) -> ResultType<Self> {
""", r"""/// ZyDesk: a socket whose questions to the whole network go out on the network that `ours`, one of
/// this computer's own addresses, belongs to. With several networks the system may pick any.
pub fn zy_multicast_from(ours: std::net::Ipv4Addr) -> std::io::Result<UdpSocket> {
    let socket = new_socket(SocketAddr::new(ours.into(), 0), false, 0)?;
    socket.set_multicast_if_v4(&ours)?;
    UdpSocket::from_std(socket.into_udp_socket())
}

impl FramedSocket {
    pub async fn new<T: ToSocketAddrs>(addr: T) -> ResultType<Self> {
""")

patch(RS_LIB, "新文件：经过路由器的直连", r"""mod zy_link;
mod zy_relay;
""", r"""mod zy_link;
mod zy_punch;
mod zy_relay;
mod zy_router;
""")

patch(RS_CLIENT, "主控端：UDP 直连的接口，先不固定对方的端口", r"""                                if let Some(s) = s {
                                    allow_err!(s.connect(peer_addr).await);
                                    udp.0 = Some(s);
                                }
""", r"""                                // ZyDesk: not connected yet, the other computer may come from
                                // another port than the server has seen (zy_punch.rs).
                                udp.0 = s;
""")

patch(RS_CLIENT, "主控端：UDP 直连改由 zy_punch 来接通", r"""        if let Some(udp_socket_nat) = udp_socket_nat {
            direct_futures.push(
                async move {
                    let (conn, kcp, typ) =
                        udp_nat_connect(udp_socket_nat, "UDP", connect_timeout).await?;
                    Ok((conn, kcp, typ, true))
                }
                .boxed(),
            );
        }
""", r"""        if let Some(udp_socket_nat) = udp_socket_nat {
            let moves = crate::zy_punch::Moves {
                ours: my_nat_type == NatType::SYMMETRIC as i32,
                theirs: peer_nat_type == NatType::SYMMETRIC,
            };
            let server = rendezvous_server.to_owned();
            direct_futures.push(
                async move {
                    // The socket that got through is not always the one that was given.
                    let socket =
                        crate::zy_punch::call(udp_socket_nat, peer, moves, &server).await?;
                    let (kcp, conn) = KcpStream::connect(socket, crate::zy_punch::TIME).await?;
                    Ok((conn, Some(kcp), "UDP", true))
                }
                .boxed(),
            );
        }
""")

patch(RS_CLIENT, "主控端：直连还在试的时候，中转先等一等", r"""        let connect_futures = vec![preferred_fut, fallback_fut];
        match select_ok(connect_futures).await {
            Ok(conn) => Ok((conn.0 .0, conn.0 .1, conn.0 .2)),
            Err(e) => Err(e),
        }
""", r"""        // ZyDesk: the relay is ready first whenever the request for TCP ends there, so it waits a
        // moment while the other one is still finding a direct way.
        let calls = crate::zy_punch::calls();
        let (conn, feedback, counts) =
            race_transports_prefer_webrtc(preferred_fut, vec![fallback_fut], patience, |r| r.0 .1)
                .await?;
        Ok((conn, feedback, counts || crate::zy_punch::calls() != calls))
""")

patch(RS_CLIENT, "主控端：中转最多等多久", r"""        let preferred_fut = fut.boxed();
""", r"""        let preferred_fut = fut.boxed();
        let patience =
            crate::zy_punch::patience(interface.get_lch().read().unwrap().direct_failures);
""")

patch(RS_CLIENT, "主控端：记下连着几次没能直连", r"""                    if !interface.is_force_relay() && (direct_failures == 0) != direct {
                        let n = if direct { 0 } else { 1 };
""", r"""                    // ZyDesk: counted, so that the relay does not wait long time and again.
                    let n = if direct {
                        0
                    } else {
                        direct_failures.saturating_add(1).clamp(1, 9)
                    };
                    if !interface.is_force_relay() && n != direct_failures {
""")

patch(RS_CLIENT, "主控端：请求或回答丢了，早一点再问一次（一）", r"""        'punch_attempts: for i in 1..=3 {
""", r"""        'punch_attempts: for i in 1..=4usize {
""")

patch(RS_CLIENT, "主控端：请求或回答丢了，早一点再问一次（二）", r"""            // below timeout should not bigger than hbbs's connection timeout.
            let attempt_deadline = Instant::now() + Duration::from_millis((i * 3000) as u64);
""", r"""            // below timeout should not bigger than hbbs's connection timeout.
            // ZyDesk: the server and the other computer talk over UDP, so the request or the answer
            // can get lost. An answer takes less than a second, from another continent too.
            let attempt_deadline =
                Instant::now() + Duration::from_millis([1000, 3000, 5000, 8000][i - 1]);
""")

patch(RS_MEDIATOR, "被控端：路由器换端口时，UDP 直连也试", r"""        let relay_v4 = ph.nat_type.enum_value() == Ok(NatType::SYMMETRIC)
            || Config::get_nat_type() == NatType::SYMMETRIC as i32
            || relay
            || (config::is_disable_tcp_listen() && ph.udp_port <= 0);
""", r"""        // ZyDesk: over UDP there often is a direct way through these routers too (zy_punch.rs). The
        // controlling side also asks for TCP, and that request is answered with the relay.
        let moves = crate::zy_punch::Moves {
            ours: Config::get_nat_type() == NatType::SYMMETRIC as i32,
            theirs: ph.nat_type.enum_value() == Ok(NatType::SYMMETRIC),
        };
        let relay_v4 = relay
            || (ph.udp_port <= 0
                && (moves.ours || moves.theirs || config::is_disable_tcp_listen()));
""")

patch(RS_MEDIATOR, "被控端：把路由器的情况带过去", r"""            self.punch_udp_hole(peer_addr, server, msg_punch, meta, slot_udp)
                .await?;
""", r"""            self.punch_udp_hole(peer_addr, moves, server, msg_punch, meta, slot_udp)
                .await?;
""")

patch(RS_MEDIATOR, "被控端：等 UDP 直连（一）", r"""    async fn punch_udp_hole(
        &self,
        peer_addr: SocketAddr,
        server: ServerPtr,
""", r"""    async fn punch_udp_hole(
        &self,
        peer_addr: SocketAddr,
        moves: crate::zy_punch::Moves,
        server: ServerPtr,
""")

patch(RS_MEDIATOR, "被控端：等 UDP 直连（二）", r"""        udp_nat_listen(
            socket_cloned.clone(),
            peer_addr,
            peer_addr,
            server,
""", r"""        udp_nat_listen(
            socket_cloned.clone(),
            peer_addr,
            peer_addr,
            Some(moves),
            server,
""")

patch(RS_MEDIATOR, "被控端：等 IPv6 直连，和以前一样", r"""                udp_nat_listen(
                    socket.clone(),
                    peer_addr_v6,
                    peer_addr_v4,
                    server,
""", r"""                udp_nat_listen(
                    socket.clone(),
                    peer_addr_v6,
                    peer_addr_v4,
                    None,
                    server,
""")

patch(RS_MEDIATOR, "被控端：等 UDP 直连（三）", r"""    peer_addr: SocketAddr,
    peer_addr_v4: SocketAddr,
    server: ServerPtr,
    mut meta: ConnectionMeta,
    slot: PunchSlot,
) -> ResultType<()> {
    let tm = Instant::now();
    let socket_cloned = socket.clone();
    let func = async {
        socket.connect(peer_addr).await?;
        let init_packet = crate::punch_udp(socket.clone(), true).await?;
""", r"""    peer_addr: SocketAddr,
    peer_addr_v4: SocketAddr,
    moves: Option<crate::zy_punch::Moves>,
    server: ServerPtr,
    mut meta: ConnectionMeta,
    slot: PunchSlot,
) -> ResultType<()> {
    let tm = Instant::now();
    let socket_cloned = socket.clone();
    let func = async {
        // ZyDesk: the socket that the other computer came in on is not always the one given.
        let (socket, init_packet) = if let Some(moves) = moves {
            crate::zy_punch::listen(socket, peer_addr, moves).await?
        } else {
            socket.connect(peer_addr).await?;
            let init_packet = crate::punch_udp(socket.clone(), true).await?;
            (socket, init_packet)
        };
""")

patch(RS_CLIENT, "主控端：再问一次时，报上路由器眼下用到的端口", r"""            socket.send(&msg_out).await?;
            // below timeout should not bigger than hbbs's connection timeout.
""", r"""            // ZyDesk: a router that gives every destination a port of its own has moved on by the
            // time the request is sent again, and the other computer looks for this one around
            // the port it is told (zy_punch.rs).
            if i > 1 && udp_nat_port > 0 && my_nat_type == NatType::SYMMETRIC as i32 {
                if let Some(port) = crate::zy_punch::port_lately(&rendezvous_server).await {
                    msg_out.mut_punch_hole_request().udp_port = port as _;
                }
            }
            socket.send(&msg_out).await?;
            // below timeout should not bigger than hbbs's connection timeout.
""")

patch(RS_MEDIATOR, "被控端：服务器只有一个地址时，不再先连一次来确认", r"""        let (socket, addr) = new_direct_udp_for(&self.host).await?;
        let socket = crate::zy_relay::roomy(socket).await;
""", r"""        // ZyDesk: without the test connection where there is nothing to choose (zy_punch.rs).
        let (socket, addr) = crate::zy_punch::socket_for(&self.host).await?;
        let socket = crate::zy_relay::roomy(socket).await;
""")

patch(RS_MEDIATOR, "被控端：用不到的引用去掉", r"""    socket_client::{self, connect_tcp, is_ipv4, new_direct_udp_for, new_udp_for},
""", r"""    socket_client::{self, connect_tcp, is_ipv4, new_udp_for},
""")

patch(RS_MEDIATOR, "自带的测试：跟上多出来的参数", r"""        mediator
            .punch_udp_hole(
                host,
                crate::server::new_for_test(),
""", r"""        mediator
            .punch_udp_hole(
                host,
                crate::zy_punch::Moves::default(),
                crate::server::new_for_test(),
""")

patch(RS_LOOP, "主控端：等待解码的画面满了时，不再丢掉最早的一张（一）", r"""#[derive(Debug, Default)]
struct FpsControl {
    refresh_times: usize,
    last_refresh_instant: Option<Instant>,
    idle_counter: usize,
    inactive_counter: usize,
}
""", r"""#[derive(Debug, Default)]
struct FpsControl {
    refresh_times: usize,
    last_refresh_instant: Option<Instant>,
    idle_counter: usize,
    inactive_counter: usize,
    // ZyDesk: what happens to the pictures when too many are waiting.
    waiting: crate::zy_smooth::Waiting,
}
""")

patch(RS_LOOP, "主控端：等待解码的画面满了时，不再丢掉最早的一张（二）", r"""                    if Self::contains_key_frame(&vf) {
                        thread
                            .video_sender
                            .send(MediaData::VideoFrame(Box::new(vf)))
                            .ok();
                    } else {
                        let video_queue = thread.video_queue.read().unwrap();
                        if video_queue.force_push(vf).is_some() {
                            drop(video_queue);
                            self.handler.refresh_video(display as _);
                        } else {
                            thread.video_sender.send(MediaData::VideoQueue).ok();
                        }
                    }
""", r"""                    // ZyDesk: when more pictures wait than there is room for, the oldest one used
                    // to be thrown away, and the decoder could not make anything of the others
                    // (see `Waiting` in zy_smooth.rs).
                    let full = thread.video_queue.read().unwrap().is_full();
                    let take = thread.fps_control.waiting.take(
                        Self::contains_key_frame(&vf),
                        full,
                        std::time::Instant::now(),
                    );
                    match take {
                        crate::zy_smooth::Take::Complete => {
                            thread
                                .video_sender
                                .send(MediaData::VideoFrame(Box::new(vf)))
                                .ok();
                        }
                        crate::zy_smooth::Take::Wait => {
                            let _ = thread.video_queue.read().unwrap().force_push(vf);
                            thread.video_sender.send(MediaData::VideoQueue).ok();
                        }
                        crate::zy_smooth::Take::LeftOut { ask } => {
                            if ask {
                                self.handler.refresh_video(display as _);
                            }
                        }
                    }
""")

patch(RS_CLIENT, "主控端：解码器只在拿到完整画面后才接着解（一）", r"""        let mut play = crate::zy_smooth::Play::default();
        let mut video_handler = None;
""", r"""        let mut play = crate::zy_smooth::Play::default();
        let mut chain = crate::zy_smooth::Chain::default();
        let mut video_handler = None;
""")

patch(RS_CLIENT, "主控端：解码器只在拿到完整画面后才接着解（二）", r"""                        let display = vf.display as usize;
                        let start = std::time::Instant::now();
                        let format = CodecFormat::from(&vf);
                        if video_handler.is_none() {
""", r"""                        let display = vf.display as usize;
                        let start = std::time::Instant::now();
                        let format = CodecFormat::from(&vf);
                        // ZyDesk: a decoder that is new, or that could not decode the last
                        // picture, is only given a complete one (see `Chain` in zy_smooth.rs).
                        let fresh = video_handler
                            .as_ref()
                            .map_or(true, |h: &VideoHandler| h.decoder.format() != format);
                        if let crate::zy_smooth::Next::LeaveOut { ask } =
                            chain.next(crate::zy_smooth::complete(&vf), fresh, start)
                        {
                            if ask {
                                session.refresh_video(display as _);
                            }
                            continue;
                        }
                        if video_handler.is_none() {
""")

patch(RS_CLIENT, "主控端：解码器只在拿到完整画面后才接着解（三）", r"""                                    log::error!("handle video frame error, {}", e);
                                    session.refresh_video(display as _);
                                }
                                _ => {}
""", r"""                                    log::error!("handle video frame error, {}", e);
                                    // ZyDesk: the ones after it are of no use to the decoder
                                    // either, and a complete one is asked for once, not for
                                    // each of them.
                                    if chain.failed(std::time::Instant::now()) {
                                        session.refresh_video(display as _);
                                    }
                                    if chain.hopeless() {
                                        handler.fail_counter = MAX_DECODE_FAIL_COUNTER;
                                    }
                                }
                                _ => {}
""")

patch(RS_CLIENT, "主控端：解码器只在拿到完整画面后才接着解（四）", r"""                    MediaData::Reset => {
                        if let Some(handler) = video_handler.as_mut() {
                            handler.reset(None);
                        }
                    }
""", r"""                    MediaData::Reset => {
                        if let Some(handler) = video_handler.as_mut() {
                            handler.reset(None);
                            chain.renewed(std::time::Instant::now());
                        }
                    }
""")

patch(RS_CLIENT, "主控端：只有完整画面解不出来，才算这种格式不能用（一）", r"""        let format = CodecFormat::from(&vf);
        if format != self.decoder.format() {
            self.reset(Some(format));
        }
        match &vf.union {
""", r"""        let format = CodecFormat::from(&vf);
        // ZyDesk: see below.
        let complete = crate::zy_smooth::complete(&vf);
        if format != self.decoder.format() {
            self.reset(Some(format));
        }
        match &vf.union {
""")

patch(RS_CLIENT, "主控端：只有完整画面解不出来，才算这种格式不能用（二）", r"""                if res.as_ref().is_ok_and(|x| *x) {
                    self.fail_counter = 0;
                } else {
                    if self.fail_counter < usize::MAX {
""", r"""                if res.as_ref().is_ok_and(|x| *x) {
                    self.fail_counter = 0;
                } else if !complete {
                    // ZyDesk: this says nothing about the decoder. The picture lacks the one
                    // before it, and the next thing the decoder gets is a complete one (see
                    // `Chain` in zy_smooth.rs). Counted like the others, a single picture that
                    // was missing made the program give up AV1 for good.
                } else {
                    if self.fail_counter < usize::MAX {
""")

patch(RS_SESSION, "主控端：同一个窗口里重新连接时，放弃过的格式再试一次", r"""        self.lc.write().unwrap().peer_info = None;
        self.reconnect_count.fetch_add(1, Ordering::SeqCst);
""", r"""        self.lc.write().unwrap().peer_info = None;
        // ZyDesk: formats that the decoder gave up get another chance with a new connection. Not
        // those of the graphics chip: where its decoder fails, it fails again.
        self.lc.write().unwrap().mark_unsupported.retain(|format| {
            matches!(
                format,
                scrap::CodecFormat::H264 | scrap::CodecFormat::H265
            )
        });
        self.reconnect_count.fetch_add(1, Ordering::SeqCst);
""")

patch(RS_VIDEO, "被控端：线路窄的时候不把 AV1 换成显卡编码（一）", r"""                                && crate::zy_smooth::too_slow(wanted, work, line.narrow())
""", r"""                                && crate::zy_smooth::too_slow(wanted, work, line.tight())
""")

patch(RS_VIDEO, "被控端：线路窄的时候不把 AV1 换成显卡编码（二）", r"""                        if sharp.filming(Duration::from_secs(3), encoded)
                            && !line.narrow()
""", r"""                        if sharp.filming(Duration::from_secs(3), encoded)
                            && !line.tight()
""")

patch(RS_VIDEO, "被控端：线路窄的时候不把 AV1 换成显卡编码（三）", r"""                    && crate::zy_smooth::rested(rested)
""", r"""                    && crate::zy_smooth::rested(rested, line.tight())
""")

patch(RS_PROTO, "协议：剪贴板图片可以按“和上一行的差”来传；长消息分块", r"""  // Special format name, only used when format is Special.
  string special_name = 6;
}

message MultiClipboards { repeated Clipboard clipboards = 1; }
""", r"""  // Special format name, only used when format is Special.
  string special_name = 6;
  // ZyDesk: a picture whose rows are differences to the row above (src/zy_parts.rs).
  bool zy_rows = 1001;
}

message MultiClipboards { repeated Clipboard clipboards = 1; }

// ZyDesk: one part of a long message, and the answer to it (src/zy_parts.rs).
message ZyPart {
  uint32 id = 1;
  uint32 index = 2;
  uint32 count = 3;
  bytes data = 4;
}

message ZyPartAnswer {
  uint32 id = 1;
  uint32 index = 2;
}
""")

patch(RS_PROTO, "协议：登录时说明自己支持什么（主控端）", r"""  bytes trusted_device_v2_token = 18;
  bool trusted_device_v2_supported = 19;
}
""", r"""  bytes trusted_device_v2_token = 18;
  bool trusted_device_v2_supported = 19;
  // ZyDesk: what this program can take (src/zy_parts.rs).
  uint32 zy_can = 1001;
}
""")

patch(RS_PROTO, "协议：登录成功时说明自己支持什么（被控端）", r"""  string platform_additions = 12;
  WindowsSessions windows_sessions = 13;
}
""", r"""  string platform_additions = 12;
  WindowsSessions windows_sessions = 13;
  // ZyDesk: what this program can take (src/zy_parts.rs).
  uint32 zy_can = 1001;
}
""")

patch(RS_PROTO, "协议：分块和它的回答", r"""    uint64 request_cursor_data = 39;
  }
}
""", r"""    uint64 request_cursor_data = 39;
    // ZyDesk: src/zy_parts.rs.
    ZyPart zy_part = 1001;
    ZyPartAnswer zy_part_answer = 1002;
  }
}
""")

patch(RS_LIB, "新文件：长消息分块", r"""mod zy_link;
mod zy_punch;
""", r"""mod zy_link;
mod zy_parts;
mod zy_punch;
""")

patch(RS_CLIP, "剪贴板：收到按“和上一行的差”传来的图片，先还原", r"""                let (width, height) =
                    super::valid_rgba_dimensions(clipboard.width, clipboard.height, data.len())?;
                Some(ClipboardData::Image(arboard::ImageData::rgba(
""", r"""                let (width, height) =
                    super::valid_rgba_dimensions(clipboard.width, clipboard.height, data.len())?;
                // ZyDesk: the rows came as differences to the row above (zy_parts.rs).
                let mut data = data;
                if clipboard.zy_rows {
                    crate::zy_parts::rows_back(&mut data, width);
                }
                Some(ClipboardData::Image(arboard::ImageData::rgba(
""")

patch(RS_CLIENT, "主控端：登录时说明自己能分块接收", r"""            os_login,
            hwid,
            avatar,
            ..Default::default()
        };
        if self.skips_saved_password() {
""", r"""            os_login,
            hwid,
            avatar,
            // ZyDesk: see zy_parts.rs.
            zy_can: crate::zy_parts::CAN,
            ..Default::default()
        };
        if self.skips_saved_password() {
""")

patch(RS_LOOP, "主控端：长的剪贴板分块发（一）状态", r"""    cursor_dedupe: CursorDedupe,
    trusted_device: crate::trusted_devices::client::Session,
}
""", r"""    cursor_dedupe: CursorDedupe,
    trusted_device: crate::trusted_devices::client::Session,
    // ZyDesk: long messages in parts (zy_parts.rs).
    zy_lane: crate::zy_parts::Lane,
}
""")

patch(RS_LOOP, "主控端：长的剪贴板分块发（二）初始值", r"""            cursor_dedupe: Default::default(),
            trusted_device: Default::default(),
        }
    }
""", r"""            cursor_dedupe: Default::default(),
            trusted_device: Default::default(),
            zy_lane: Default::default(),
        }
    }
""")

patch(RS_LOOP, "主控端：长的剪贴板分块发（三）登录成功时记下对方支持什么", r"""                        let peer_version = pi.version.clone();
                        let peer_platform = pi.platform.clone();
                        self.set_peer_info(&pi);
""", r"""                        let peer_version = pi.version.clone();
                        let peer_platform = pi.platform.clone();
                        // ZyDesk: what the other side can take (zy_parts.rs). Only a session that
                        // works at the desktop has a clipboard.
                        self.zy_lane.begin(
                            if self.handler.is_default() { pi.zy_can } else { 0 },
                            &peer_platform,
                            true,
                            std::time::Instant::now(),
                        );
                        self.set_peer_info(&pi);
""")

patch(RS_LOOP, "主控端：长的剪贴板分块发（四）连接刚建立时的那一份", r"""                if let Some(msg) = msg {
                    allow_err!(peer.send(&msg).await);
                }
            }
            Data::Message(msg) => {
""", r"""                // ZyDesk: a long one goes in parts (zy_parts.rs).
                let msg = msg.and_then(|msg| self.zy_lane.outgoing(msg, std::time::Instant::now()));
                if let Some(msg) = msg {
                    allow_err!(peer.send(&msg).await);
                }
            }
            Data::Message(msg) => {
""")

patch(RS_LOOP, "主控端：长的剪贴板分块发（五）平时的", r"""                    _ => {}
                }
                allow_err!(peer.send(&msg).await);
            }
            Data::SendFiles((id, r#type, path, to, file_num, include_hidden, is_remote)) => {
""", r"""                    _ => {}
                }
                // ZyDesk: a long clipboard goes in parts, and waits for a window that is in use
                // (zy_parts.rs). It used to be written here in one piece, in front of the keys,
                // the mouse and the answers to the other side, which then sent no more pictures:
                // nothing moved for ten seconds and more.
                if self.zy_lane.keeps() && !self.handler.is_text_clipboard_required() {
                    self.zy_lane.forget();
                }
                if let Some(msg) = self.zy_lane.outgoing(msg, std::time::Instant::now()) {
                    allow_err!(peer.send(&msg).await);
                }
            }
            Data::SendFiles((id, r#type, path, to, file_num, include_hidden, is_remote)) => {
""")

patch(RS_LOOP, "主控端：长的剪贴板分块发（六）一块一块地发，和别的事情轮着来", r"""                        _ = self.timer.tick() => {
                            if last_recv_time.elapsed() >= SEC30 {
""", r"""                        // ZyDesk: the next part of a long clipboard (zy_parts.rs).
                        _ = std::future::ready(()), if self.zy_lane.has_part() => {
                            if let Some(part) = self.zy_lane.part() {
                                allow_err!(peer.send(&part).await);
                            }
                        }
                        _ = self.timer.tick() => {
                            if last_recv_time.elapsed() >= SEC30 {
""")

patch(RS_LOOP, "主控端：对方分块发来的剪贴板，收齐了再处理", r"""        if let Ok(msg_in) = Message::parse_from_bytes(&data) {
            match msg_in.union {
                Some(message::Union::VideoFrame(vf)) => {
""", r"""        if let Ok(msg_in) = Message::parse_from_bytes(&data) {
            // ZyDesk: a long clipboard comes in parts (zy_parts.rs).
            let msg_in = match self.zy_lane.incoming(msg_in, std::time::Instant::now()) {
                crate::zy_parts::Incoming::Pass(msg) => msg,
                crate::zy_parts::Incoming::Answer(answer) => {
                    allow_err!(peer.send(&answer).await);
                    return true;
                }
                crate::zy_parts::Incoming::Whole(answer, msg) => {
                    allow_err!(peer.send(&answer).await);
                    msg
                }
                crate::zy_parts::Incoming::Nothing => return true,
            };
            match msg_in.union {
                Some(message::Union::VideoFrame(vf)) => {
""")

patch(RS_CONN, "被控端：长的剪贴板分块发（一）状态", r"""    zy_flow: crate::zy_smooth::Flow,
""", r"""    zy_flow: crate::zy_smooth::Flow,
    // ZyDesk: long messages in parts (zy_parts.rs).
    zy_lane: crate::zy_parts::Lane,
""")

patch(RS_CONN, "被控端：长的剪贴板分块发（二）初始值", r"""            zy_flow: Default::default(),
""", r"""            zy_flow: Default::default(),
            zy_lane: Default::default(),
""")

patch(RS_CONN, "被控端：长的剪贴板分块发（三）登录成功时记下对方支持什么", r"""        self.authorized = true;
        self.unauthorized_id = None;
""", r"""        self.authorized = true;
        self.unauthorized_id = None;
        // ZyDesk: what the other side can take (zy_parts.rs).
        self.zy_lane.begin(
            self.lr.zy_can,
            &self.lr.my_platform,
            false,
            std::time::Instant::now(),
        );
""")

patch(RS_CONN, "被控端：登录成功时说明自己能分块接收", r"""            username: username.clone(),
            version: VERSION.to_owned(),
            ..Default::default()
        };
""", r"""            username: username.clone(),
            version: VERSION.to_owned(),
            // ZyDesk: see zy_parts.rs.
            zy_can: crate::zy_parts::CAN,
            ..Default::default()
        };
""")

patch(RS_CONN, "被控端：长的剪贴板分块发（四）一块一块地发，和画面轮着来", r"""                    let msg: &Message = &msg;
                    conn.zy_flow.passed(msg.compute_size() as _);
                    if let Err(err) = conn.stream.send(msg).await {
                        conn.on_close(&err.to_string(), true).await;
                        break;
                    }
                },
""", r"""                    // ZyDesk: a long clipboard goes in parts, between the pictures (zy_parts.rs).
                    // Written here in one piece, it stood in front of the pictures until it was
                    // through the line, and nothing was read meanwhile.
                    let Some(msg) = conn.zy_lane.outgoing_shared(msg, std::time::Instant::now()) else {
                        continue;
                    };
                    let msg: &Message = &msg;
                    conn.zy_flow.passed(msg.compute_size() as _);
                    if let Err(err) = conn.stream.send(msg).await {
                        conn.on_close(&err.to_string(), true).await;
                        break;
                    }
                },
                // ZyDesk: the next part of a long clipboard.
                _ = std::future::ready(()), if conn.zy_lane.has_part() => {
                    conn.zy_lane.round_trip(conn.network_delay);
                    if let Some(part) = conn.zy_lane.part() {
                        conn.zy_flow.passed(part.compute_size() as _);
                        if let Err(err) = conn.stream.send(&part).await {
                            conn.on_close(&err.to_string(), true).await;
                            break;
                        }
                    }
                },
""")

patch(RS_CONN, "被控端：对方分块发来的剪贴板，收齐了再处理", r"""            if let Some(message) = self.authorized_scope_violation(&msg) {
                return self.handle_authorized_scope_violation(message).await;
            }
        }
        // After handling CloseReason messages, proceed to process other message types
""", r"""            if let Some(message) = self.authorized_scope_violation(&msg) {
                return self.handle_authorized_scope_violation(message).await;
            }
        }
        // ZyDesk: a long clipboard comes in parts (zy_parts.rs).
        let msg = if self.authorized {
            match self.zy_lane.incoming(msg, std::time::Instant::now()) {
                crate::zy_parts::Incoming::Pass(msg) => msg,
                crate::zy_parts::Incoming::Answer(answer) => {
                    self.send(answer).await;
                    return true;
                }
                crate::zy_parts::Incoming::Whole(answer, msg) => {
                    self.send(answer).await;
                    msg
                }
                crate::zy_parts::Incoming::Nothing => return true,
            }
        } else {
            msg
        };
        // After handling CloseReason messages, proceed to process other message types
""")


# ---------------------------------------------------------------- 9l. 连接质量面板（版本 18）
patch(OVERLAY, "连接质量面板：文字跟随界面语言（一）", r"""                      _row("Speed", qualityMonitorModel.data.speed ?? '-'),
                      _row("FPS", qualityMonitorModel.data.fps ?? '-'),
                      // let delay be 0 if fps is 0
                      _row(
                          "Delay",
""", r"""                      _row(translate("Speed"),
                          qualityMonitorModel.data.speed ?? '-'),
                      _row(translate("FPS"), qualityMonitorModel.data.fps ?? '-'),
                      // let delay be 0 if fps is 0
                      _row(
                          translate("Delay"),
""")

patch(OVERLAY, "连接质量面板：文字跟随界面语言（二），加一行连接方式", r"""                      _row("Target Bitrate",
                          "${qualityMonitorModel.data.targetBitrate ?? '-'}kb"),
                      _row(
                          "Codec", qualityMonitorModel.data.codecFormat ?? '-'),
                      _row("Chroma", qualityMonitorModel.data.chroma ?? '-'),
""", r"""                      _row(translate("Target Bitrate"),
                          "${qualityMonitorModel.data.targetBitrate ?? '-'}kb"),
                      _row(translate("Codec"),
                          qualityMonitorModel.data.codecFormat ?? '-'),
                      _row(translate("Chroma"),
                          qualityMonitorModel.data.chroma ?? '-'),
                      // ZyDesk: the same as the icon on the tab.
                      if (qualityMonitorModel.parent.target?.ffiModel.direct !=
                          null)
                        _row(
                            translate("Connection type"),
                            translate(
                                qualityMonitorModel.parent.target?.ffiModel
                                            .direct ==
                                        true
                                    ? "Direct"
                                    : "Relayed")),
""")


# ---------------------------------------------------------------- 10. 中文翻译

# 界面代码里写的是英文（左边），中文界面显示右边；别的语言显示英文原文。
CN_NEW = [
    ("Remote Control", "远程控制"),
    ("Device List", "设备列表"),
    ("Membership", "会员中心"),
    ("This computer", "本设备"),
    ("Device code", "设备代码"),
    ("Online", "在线"),
    ("Offline", "离线"),
    ("Getting ready", "连接中"),
    ("Paused", "已暂停"),
    ("Permanent password", "安全密码"),
    ("Set", "设置"),
    ("Modify", "修改"),
    ("Already set", "已设置"),
    ("Not set", "未设置"),
    ("Turn off remote access", "关闭远程访问"),
    ("This computer is being controlled remotely. If you turn this off, the connection ends at once, and the computer cannot be controlled again until this is turned back on at the computer itself.", "本设备正在被远程控制。关闭后，当前连接将立即断开，且需在本设备上重新开启后才能再次远程连接。"),
    ("Turn off", "关闭"),
    ("This computer is being controlled remotely. If you quit, the connection ends at once, and the computer cannot be controlled again until this program is opened on it.", "本设备正在被远程控制。退出后，当前连接将立即断开，且需在本设备上重新打开本软件后才能再次远程连接。"),
    ("Are you sure you want to quit?", "确定要退出吗？"),
    ("Keeps the picture smooth over long distances or unstable networks. When off, only TCP is used.", "距离较远或网络不稳定时，画面更流畅。关闭后仅使用 TCP。"),
    ("Takes effect only when UDP is enabled.", "仅在启用 UDP 传输时生效。"),
    ("Show", "显示"),
    ("Hide", "隐藏"),
    ("Copy", "复制"),
    ("Allow others to control this computer", "允许远程本设备"),
    ("Control another computer", "远程控制设备"),
    ("Control desktop", "远程控制"),
    ("Open-source notices", "开源软件声明"),
    ("Modified version, built on", "修改版本构建于"),
    ("is based on the open-source software", "基于开源软件"),
    ("with modifications.", "修改而成。"),
    ("This software is released under the GNU AGPL-3.0 license, with no warranty. You may redistribute it under the terms of that license.", "本软件按 GNU AGPL-3.0 许可证发布，不提供任何担保。您可以按该许可证的条款再分发本软件。"),
    ("Source code", "源代码"),
    ("License text", "许可证全文"),
    ("Technical information", "技术信息"),
    ("Check for updates", "检查更新"),
    ("Checking for updates...", "正在检查更新..."),
    ("You are using the latest version.", "当前已是最新版本"),
    ("Could not check for updates. Please check your network and try again.", "检查更新失败，请检查网络后重试"),
    ("Online update is available in the installed version only.", "免安装运行的版本不支持在线更新，请安装后使用"),
    ("Online update is not enabled in this build.", "此版本未开启在线更新"),
    ("Membership and the high-speed channel are under development.", "会员服务即将上线，敬请期待。"),
    ("New version available", "发现新版本"),
    ("Repair installation", "修复安装"),
    ("The last update did not finish and some program files are still the old version. Update again to repair.", "检测到上次更新未完成，部分程序文件仍为旧版本。请点击“立即更新”完成修复。"),
    ("Current version", "当前版本"),
    ("New version", "最新版本"),
    ("Later", "暂不更新"),
    ("Update now", "立即更新"),
    ("Updated successfully!", "更新成功"),
    ("Update failed!", "更新失败，请稍后重试"),
    ("Open main window", "打开主界面"),
    ("Install now", "立即安装"),
    ("Reinstall", "重新安装"),
    ("Secure and smooth remote control", "安全、流畅的远程控制软件"),
    ("An earlier version is installed on this device and will be updated.", "检测到本设备已安装旧版本，将更新为当前版本"),
    ("This version is already installed on this device.", "本设备已安装当前版本"),
    ("Installing, please wait...", "正在安装，请稍候..."),
    ("Updating, please wait...", "正在更新，请稍候..."),
    ("I have read and agree to the", "我已阅读并同意"),
    ("Software License Agreement", "《软件许可协议》"),
    ("Installation complete", "安装完成"),
    ("Update complete", "更新完成"),
    ("is now installed on this device.", "已安装到本设备"),
    ("Open install location", "打开安装位置"),
    ("Launch now", "立即体验"),
    ("Installation failed, please try again.", "安装未能完成，请重试。"),
    ("License Agreement", "软件许可协议"),
    ("Error code", "错误代码"),
    ("Uninstall", "卸载"),
    ("Are you sure you want to uninstall RustDesk?", "确定要卸载 RustDesk 吗？"),
    ("After uninstalling, other devices can no longer control this device remotely.", "卸载后，其他设备将无法远程控制本设备。"),
    ("2FA", "双重认证"),
    ("WOL", "局域网唤醒"),
    ("Official website", "官方网站"),
    ("RDP", "远程桌面连接 (RDP)"),
    ("Token", "令牌 (Token)"),
    ("Delay", "延迟"),
    ("Target Bitrate", "目标码率"),
    ("Chroma", "色度"),
    ("Connection type", "连接方式"),
    ("Direct", "直连"),
    ("Relayed", "中继"),
]

# 官方已有的中文说法，换成行业里通用的叫法：（英文原文，官方的中文，新的中文）
CN_CHANGE = [
    ("Unlock with PIN", "使用 PIN 码解锁设置", "使用 PIN 码保护设置"),
    ("length>=8", "长度不小于 8", "至少 8 位"),
    ("enable-bot-tip", "如果您启用此功能，您可以从您的机器人接收双重认证码，亦可作为连线通知之用。", "启用后，可以通过您的机器人接收双重认证验证码，也可以接收连接通知。"),
    ("connecting_status", "正在接入 RustDesk 网络...", "正在连接服务器..."),
    ("not_ready_status", "未就绪，请检查网络连接", "未连接到服务器，请检查网络连接"),
    ("Service is not running", "服务未运行", "远程服务已暂停，本设备暂不可被远程控制"),
    ("Start service", "启动服务", "立即恢复"),
    ("Service is running", "服务正在运行", "正在后台运行"),
    ("install_tip", "你正在运行未安装版本，由于 UAC 限制，作为被控端，会在某些情况下无法控制鼠标键盘，或者录制屏幕，请点击下面的按钮将 RustDesk 安装到系统，从而规避上述问题。", "当前为免安装运行：关闭窗口即退出，被控时可能无法操作需要管理员权限的窗口。建议安装后使用。"),
    ("install_daemon_tip", "为了开机启动，请安装系统服务。", "后台服务未安装，开机后将无法被远程控制，请点击下方按钮安装。"),
    ("Your installation is lower version.", "你安装的版本比当前运行的低。", "本设备已安装的版本较旧，建议更新。"),
    ("Click to upgrade", "点击这里升级", "立即更新"),
    ("Enter Remote ID", "输入对方 ID", "请输入远程设备代码"),
    ("Transfer file", "传输文件", "文件传输"),
    ("Terminal", "终端", "远程终端"),
    ("Terminal (Run as administrator)", "终端（以管理员身份运行）", "远程终端（以管理员身份运行）"),
    ("Recent sessions", "最近访问过", "最近连接"),
    ("Discovered", "已发现", "局域网设备"),
    ("Address book", "地址簿", "我的设备"),
    ("My address book", "我的地址簿", "我的设备"),
    ("Add to address book", "添加到地址簿", "添加到我的设备"),
    ("pull_ab_failed_tip", "获取地址簿失败", "获取设备列表失败"),
    ("push_ab_failed_tip", "上传地址簿失败", "同步设备列表失败"),
    ("synced_peer_readded_tip", "最近会话中存在的设备将会被重新同步到地址簿。", "最近连接中的设备会重新同步到我的设备。"),
    ("Sync with recent sessions", "同步最近会话", "同步最近连接"),
    ("empty_recent_tip", "无最近会话，是时候开始新会话了！", "暂无最近连接的设备"),
    ("empty_favorite_tip", "还没有收藏的被控端？找一个人连接并将其添加到收藏吧！", "暂无收藏的设备，可在设备菜单中选择“加入收藏”"),
    ("empty_lan_tip", "情况不妙，似乎未发现任何被控端！", "未发现局域网内的设备"),
    ("empty_address_book_tip", "似乎目前地址簿内无被控端", "暂无设备"),
    ("Empty", "空空如也", "暂无设备"),
    ("Add to Favorites", "加入到收藏", "加入收藏"),
    ("Remove from Favorites", "从收藏中删除", "取消收藏"),
    ("Always connect via relay", "强制走中继连接", "始终使用中继连接"),
    ("Search ID", "查找 ID", "搜索设备"),
    ("Add ID", "增加 ID", "添加设备"),
    ("Remote ID", "远程 ID", "设备代码"),
    ("ID", "ID", "设备代码"),
    ("Change ID", "更改 ID", "更改设备代码"),
    ("Your new ID", "你的新 ID", "新的设备代码"),
    ("Invalid ID", "无效 ID", "设备代码无效"),
    ("id_change_tip", "只可以使用字母 a-z, A-Z, 0-9, - (dash), _ (下划线)。首字母必须是 a-z, A-Z。长度在 6 与 16 之间。", "仅支持字母 a-z、A-Z、数字 0-9、短横线 - 和下划线 _，须以字母开头，长度为 6 至 16 位。"),
    ("One-time Password", "一次性密码", "临时密码"),
    ("Use one-time password", "使用一次性密码", "仅使用临时密码"),
    ("One-time password length", "一次性密码长度", "临时密码长度"),
    ("Set one-time password length", "设置一次性密码长度", "设置临时密码长度"),
    ("Numeric one-time password", "一次性密码为数字", "临时密码仅使用数字"),
    ("Refresh Password", "刷新密码", "刷新临时密码"),
    ("Use permanent password", "使用固定密码", "仅使用安全密码"),
    ("Use both passwords", "同时使用两种密码", "临时密码和安全密码均可使用"),
    ("Set permanent password", "设置固定密码", "设置安全密码"),
    ("Set Password", "设置密码", "设置安全密码"),
    ("password-hidden-tip", "永久密码已设置（已隐藏）", "已设置安全密码（已隐藏）"),
    ("remote_restarting_tip", "远程设备正在重启, 请关闭当前提示框, 并在一段时间后使用永久密码重新连接", "远程设备正在重启，请关闭此提示，稍后使用安全密码重新连接。"),
    ("hide_cm_tip", "在只允许密码连接并且只用固定密码的情况下才允许隐藏", "仅在“仅通过密码验证”且“仅使用安全密码”时才可隐藏"),
    ("Accept sessions via password", "只允许密码访问", "仅通过密码验证"),
    ("Accept sessions via click", "只允许点击访问", "仅通过手动同意"),
    ("Accept sessions via both", "允许密码或点击访问", "密码验证或手动同意均可"),
    ("The confirmation is not identical.", "两次输入不匹配", "两次输入的密码不一致"),
    ("Password Required", "需要密码", "密码验证"),
    ("verify_rustdesk_password_tip", "验证 RustDesk 密码", "请输入远程设备的临时密码或安全密码"),
    ("Enter your password", "输入密码", "请输入密码"),
    ("Logging in...", "正在登录...", "正在验证..."),
    ("Do you want to enter again?", "是否要再次输入？", "是否重新输入？"),
    ("Connection Error", "连接错误", "连接失败"),
    ("Reset by the peer", "连接被对方关闭", "连接已被对方断开"),
    ("Connection in progress. Please wait.", "正在进行连接，请稍候。", "正在连接，请稍候..."),
    ("Please try 1 minute later", "一分钟后再试", "请 1 分钟后再试"),
    ("Login Error", "登录错误", "验证失败"),
    ("Connected, waiting for image...", "已连接，等待画面传输...", "已连接，正在加载画面..."),
    ("ID does not exist", "ID 不存在", "设备代码不存在，请核对后重试"),
    ("Failed to connect to rendezvous server", "连接注册服务器失败", "无法连接服务器，请检查网络"),
    ("Remote desktop is offline", "远程电脑处于离线状态", "远程设备不在线"),
    ("Key mismatch", "Key 不匹配", "密钥不匹配"),
    ("Failed to connect via rendezvous server", "无法通过注册服务器建立连接", "无法通过服务器建立连接"),
    ("Failed to make direct connection to remote desktop", "无法直接连接到远程桌面", "无法与远程设备建立直连"),
    ("Closed manually by the peer", "被对方手动关闭", "对方已结束本次远程"),
    ("Please wait for the remote side to accept your session request...", "请等待对方接受你的连接...", "正在等待对方同意..."),
    ("Connection failed due to inactivity", "由于长时间无操作, 连接被自动断开", "长时间无操作，连接已自动断开"),
    ("Are you sure to close the connection?", "是否确认关闭连接？", "确定要断开连接吗？"),
    ("Your ID is blocked by the peer", "你的 ID 已被对方阻止", "您的设备代码已被对方屏蔽"),
    ("Your ip is blocked by the peer", "你的 IP 已被对方阻止", "您的 IP 已被对方屏蔽"),
    ("Too frequent", "修改太频繁，请稍后再试", "操作过于频繁，请稍后再试"),
    ("Retry", "再试", "重试"),
    ("OK", "确认", "确定"),
    ("Privacy mode", "隐私模式", "隐私屏"),
    ("Enter privacy mode", "进入隐私模式", "开启隐私屏"),
    ("Exit privacy mode", "退出隐私模式", "关闭隐私屏"),
    ("Enable privacy mode", "允许隐私模式", "允许开启隐私屏"),
    ("Someone turns on privacy mode, exit", "其他用户使用隐私模式，退出", "其他用户已开启隐私屏，本次连接已退出"),
    ("no_need_privacy_mode_no_physical_displays_tip", "没有物理显示器，没必要使用隐私模式。", "远程设备没有物理显示器，无需开启隐私屏。"),
    ("Peer denied", "被控端拒绝", "对方已拒绝"),
    ("Peer exit", "被控端退出", "对方已退出"),
    ("Failed to turn off", "退出失败", "关闭失败"),
    ("Turned off", "退出", "已关闭"),
    ("Block user input", "阻止用户输入", "禁用对方键鼠"),
    ("Unblock user input", "取消阻止用户输入", "恢复对方键鼠"),
    ("Enable blocking user input", "允许阻止用户输入", "允许禁用本机键鼠"),
    ("Good image quality", "画质最优化", "画质优先"),
    ("Balanced", "平衡", "均衡"),
    ("Optimize reaction time", "速度最优化", "流畅优先"),
    ("Custom Image Quality", "设置画面质量", "自定义画质"),
    ("Show quality monitor", "显示质量监测", "显示连接质量"),
    ("Lock after session end", "会话结束后锁定远程电脑", "远程结束后锁定对方设备"),
    ("Insert Ctrl + Alt + Del", "插入 Ctrl + Alt + Del", "发送 Ctrl + Alt + Del"),
    ("Select Monitor", "选择监视器", "选择显示器"),
    ("Adjust Window", "调节窗口", "调整窗口"),
    ("Chat", "聊天消息", "聊天"),
    ("Write a message", "输入聊天消息", "请输入消息"),
    ("elevated_foreground_window_tip", "远端桌面的当前窗口需要更高的权限才能操作, 暂时无法使用鼠标键盘, 可以请求对方最小化当前窗口, 或者在连接管理窗口点击提升。为避免这个问题，建议在远端设备上安装本软件。", "远程设备当前窗口需要管理员权限，暂时无法操作键盘和鼠标。可请对方将该窗口最小化，或在连接管理窗口中点击“提升权限”。建议在远程设备上安装本软件，以避免此问题。"),
    ("request_elevation_tip", "如果对面有人, 也可以请求提升权限。", "如果对方设备旁有人，也可以请求对方提升权限。"),
    ("Choose this if the remote account is administrator", "当对面电脑是管理员账号时选择该选项", "对方设备当前登录的是管理员账号时选择此项"),
    ("Supported only in the installed version.", "仅在以安装版本受支持。", "仅安装版支持此功能。"),
    ("Request access to your device", "请求访问你的设备", "请求远程控制本设备"),
    ("Disconnected", "会话已结束", "已断开"),
    ("Receive", "接受", "接收"),
    ("Service", "服务", "远程服务"),
    ("Start", "启动", "恢复"),
    ("Stop", "停止", "暂停"),
    ("Dark", "黑暗", "深色"),
    ("Light", "明亮", "浅色"),
    ("Dark Theme", "暗黑主题", "深色主题"),
    ("Light Theme", "明亮主题", "浅色主题"),
    ("Account", "账户", "账号"),
    ("Logout", "登出", "退出登录"),
    ("Confirm before closing multiple tabs", "关闭多个标签页时向您确认", "关闭多个标签页前先确认"),
    ("Open connection in new tab", "在选项卡中打开新连接", "在新标签页中打开连接"),
    ("Check for software update on startup", "启动时检查软件更新", "启动时自动检查更新"),
    ("Remove wallpaper during incoming sessions", "接受会话时移除桌面壁纸", "被控时隐藏桌面壁纸"),
    ("Automatically record incoming sessions", "自动录制传入会话", "被控时自动录屏"),
    ("Automatically record outgoing sessions", "自动录制传出会话", "主控时自动录屏"),
    ("keep-awake-during-outgoing-sessions-label", "传出会话期间保持屏幕常亮", "主控期间保持屏幕常亮"),
    ("keep-awake-during-incoming-sessions-label", "传入会话期间保持屏幕常亮", "被控期间保持屏幕常亮"),
    ("Deny LAN discovery", "拒绝局域网发现", "禁止被局域网发现"),
    ("auto_disconnect_option_tip", "自动关闭不活跃的会话", "长时间无操作时自动断开连接"),
    ("Enable remote printer", "启用远程打印机", "允许远程打印"),
    ("Enable terminal", "启用终端", "允许使用远程终端"),
    ("ID whitelisting", "ID 白名单", "设备代码白名单"),
    ("Use ID whitelisting", "只允许白名单上的 ID 访问", "只允许白名单上的设备代码访问"),
    ("id_whitelist_tip", "只有白名单里的 ID 才能访问本机", "只有白名单里的设备代码才能访问本机"),
    ("share_warning_tip", "上述的字段為共享且对其他人可见。", "以上字段为共享内容，对其他人可见。"),
    ("Personal", "个人的", "个人"),
    ("Username missed", "用户名没有填写", "请输入用户名"),
    ("Password missed", "密码没有填写", "请输入密码"),
    ("Wrong credentials", "提供的登录信息错误", "用户名或密码错误"),
    ("The verification code is incorrect or has expired", "验证码错误或已超时", "验证码错误或已过期"),
    ("Installation Path", "安装路径", "安装位置"),
    ("Create start menu shortcuts", "创建启动菜单快捷方式", "创建开始菜单快捷方式"),
    ("Create desktop icon", "创建桌面图标", "创建桌面快捷方式"),
    ("Change Path", "更改路径", "更改"),
    ("Run without install", "不安装直接运行", "免安装运行"),
    ("Preparing for installation ...", "准备安装...", "正在准备更新..."),
    ("No transfers in progress", "无进行中的传输", "暂无传输任务"),
    ("Do this for all conflicts", "应用于其它冲突", "对所有冲突执行此操作"),
    ("This is irreversible!", "此操作不可逆！", "此操作无法撤销！"),
    ("Elevate", "提权", "提升权限"),
    ("Elevation Error", "提权失败", "提升权限失败"),
    ("Request Elevation", "请求提权", "请求提升权限"),
    ("Elevate successfully", "提权成功", "提升权限成功"),
    ("Accept and Elevate", "接受并提权", "接受并提升权限"),
    ("accept_and_elevate_btn_tooltip", "接受连接并提升 UAC 权限", "接受连接并提升权限"),
    ("Please wait for confirmation of UAC...", "请等待对方确认 UAC...", "请等待对方在系统的权限确认窗口中确认..."),
    ("still_click_uac_tip", "依然需要被控端用户在运行 RustDesk 的 UAC 窗口点击确认。", "仍需对方在系统弹出的权限确认窗口中点击确认。"),
    ("wait_accept_uac_tip", "请等待远端用户确认 UAC 对话框。", "请等待对方在系统的权限确认窗口中确认。"),
    ("Ask the remote user for authentication", "请求远端用户授权", "请求对方授权"),
    ("Transmit the username and password of administrator", "发送管理员账号的用户名密码", "输入管理员账号的用户名和密码"),
    ("Enable TCP hole punching", "启用 TCP 打洞", "启用 TCP 直连"),
    ("Enable UDP hole punching", "启用 UDP 打洞", "启用 UDP 传输"),
    ("Enable IPv6 P2P connection", "启用 IPv6 P2P 连接", "启用 IPv6 直连"),
    ("Enable WebRTC P2P connection", "启用 WebRTC P2P 连接", "启用 WebRTC 直连"),
    ("Too short, at least 6 characters.", "太短了，至少 6 个字符", "密码长度不能少于 6 位"),
    ("Empty Username", "空用户名", "请输入用户名"),
    ("Empty Password", "空密码", "请输入密码"),
    ("This file exists, skip or overwrite this file?", "这个文件/文件夹已存在，跳过/覆盖？", "该文件或文件夹已存在，请选择跳过或覆盖"),
    ("Closed manually by web console", "被 web 控制台手动关闭", "连接已被管理员断开"),
    ("Refresh random password", "刷新随机密码", "刷新临时密码"),
    ("Set your own password", "设置密码", "设置安全密码"),
    ("Stop service", "停止服务", "暂停远程服务"),
    ("Enable service", "允许服务", "开启远程服务"),
    ("Your Desktop", "你的桌面", "本设备"),
    ("desk_tip", "你的桌面可以通过下面的 ID 和密码访问。", "其他设备可通过下方的设备代码和密码远程控制本设备。"),
    ("id_whitelist_caveat_tip", "ID 由对端客户端上报，白名单用于减少暴露面，不能替代密码或 2FA", "设备代码由对方客户端上报，白名单仅用于减少暴露面，不能替代密码或双重认证"),
    ("Your Device", "你的设备", "您的设备"),
    ("Please confirm if you want to share your desktop?", "请确认是否要让对方访问你的桌面？", "请确认是否允许对方访问您的桌面？"),
    ("android_new_connection_tip", "收到新的连接控制请求，对方想要控制你当前的设备。", "收到新的连接控制请求，对方想要控制您当前的设备。"),
    ("wayland_experiment_tip", "Wayland 支持处于实验阶段，如果你需要使用无人值守访问，请使用 X11。", "Wayland 支持处于实验阶段，如果您需要使用无人值守访问，请使用 X11。"),
    ("software_render_tip", "如果你使用英伟达显卡, 并且远程窗口在会话建立后会立刻关闭, 那么安装 nouveau 驱动并且选择使用软件渲染可能会有帮助。重启软件后生效。", "如果您使用英伟达显卡，并且远程窗口在会话建立后立刻关闭，安装 nouveau 驱动并选择使用软件渲染可能会有帮助。重启软件后生效。"),
    ("scam_title", "你可能被骗了！", "您可能被骗了！"),
    ("scam_text1", "如果你正在和素不相识的人通话，而对方要求你使用 RustDesk 启动服务，请勿继续操作并立刻挂断电话。", "如果您正在和素不相识的人通话，而对方要求您使用 RustDesk 启动服务，请勿继续操作并立刻挂断电话。"),
    ("wayland-keyboard-input-consent-tip", "你在这台远程电脑上输入的内容（包括密码）可能被远程电脑上的其他程序读取。", "您在这台远程电脑上输入的内容（包括密码）可能被远程电脑上的其他程序读取。"),
    ("setup_server_tip", "如果需要更快连接速度，你可以选择自建服务器", "如果需要更快连接速度，您可以选择自建服务器"),
    ("Installation Successful!", "安装成功!", "安装成功"),
    ("Installation failed!", "安装失败!", "安装失败"),
    ("server-oss-not-support-tip", "注意：RustDesk 开源服务器 (OSS server) 不包含此功能。", "注意：开源版服务器不支持此功能。"),
    ("Email verification code must be 6 characters.", "Email 验证码必须是 6 个字符。", "邮箱验证码必须是 6 位。"),
    ("idd_not_support_under_win10_2004_tip", "不支持 Indirect display driver 。需要 Windows 10 版本 2004 及更高的版本。", "当前系统不支持虚拟显示器，需要 Windows 10 2004 或更高版本。"),
]

# 官方的中文里带引号、花括号或换行符号的词条，上面那种写法表达不了，这里整行替换：
# （官方的整行，新的整行）。左右两边都是源码里的原样写法
CN_RAW = [
    (r'''        ("enable-bot-desc", "1. 开启与 @BotFather 的对话。\n2. 发送命令 \"/newbot\"。 您将在完成此步骤后收到权杖 (Token)。\n3. 开始与您刚创建的机器人的对话。发送一则以正斜杠 (\"/\") 开头的消息来启用它，例如 \"/hello\"。"),''',
     r'''        ("enable-bot-desc", "1. 打开与 @BotFather 的对话。\n2. 发送命令 \"/newbot\"，完成后您会收到令牌 (Token)。\n3. 打开与刚创建的机器人的对话，发送一条以斜杠 (\"/\") 开头的消息来启用它，例如 \"/hello\"。"),'''),
    (r'''        ("Downloading {}", "正在下载 {}"),''',
     r'''        ("Downloading {}", "正在下载 {} 更新"),'''),
    (r'''        ("{}-to-update-tip", "即将关闭 {} ，并安装新版本。"),''',
     r'''        ("{}-to-update-tip", "下载完成，即将关闭 {} 并安装新版本。"),'''),
    (r'''        ("download-new-version-failed-tip", "下载失败，您可以重试或者点击\"下载\"按钮，从发布网址下载，并手动升级。"),''',
     r'''        ("download-new-version-failed-tip", "下载失败。您可以重试，或点击“下载”前往下载页，手动下载安装。"),'''),
    (r'''        ("update-failed-check-msi-tip", "安装方式检测失败。请点击\"下载\"按钮，从发布网址下载，并手动升级。"),''',
     r'''        ("update-failed-check-msi-tip", "无法确认安装方式。请点击“下载”前往下载页，手动下载安装。"),'''),
    (r'''        ("relay_hint_tip", "可能无法直连，可以尝试中继连接。\n另外，如果想直接使用中继连接，可以在 ID 后面添加/r，如果最近访问里存在该卡片，也可以在卡片选项里选择强制走中继连接。"),''',
     r'''        ("relay_hint_tip", "可能无法直连，可以尝试中继连接。\n如需始终使用中继连接，可在设备代码后面加上 /r；该设备已在“最近连接”里时，也可在它的菜单中选择“始终使用中继连接”。"),'''),
    (r'''        ("Install {} Printer", "安装 {} 打印机"),''',
     r'''        ("Install {} Printer", "安装 {} 虚拟打印机（用于远程打印）"),'''),
    (r'''        ("config_acc", "为了能够远程控制你的桌面, 请给予 RustDesk \"辅助功能\" 权限。"),''',
     r'''        ("config_acc", "为了能够远程控制您的桌面，请给予 RustDesk \"辅助功能\" 权限。"),'''),
    (r'''        ("config_screen", "为了能够远程访问你的桌面, 请给予 RustDesk \"屏幕录制\" 权限。"),''',
     r'''        ("config_screen", "为了能够远程访问您的桌面，请给予 RustDesk \"屏幕录制\" 权限。"),'''),
    (r'''        ("config_input", "为了能够通过键盘控制远程桌面, 请给予 RustDesk \"输入监控\" 权限。"),''',
     r'''        ("config_input", "为了能够通过键盘控制远程桌面，请给予 RustDesk \"输入监控\" 权限。"),'''),
    (r'''        ("android_input_permission_tip1", "为了让远程设备通过鼠标或触屏控制您的安卓设备，你需要允许 RustDesk 使用\"无障碍\"服务。"),''',
     r'''        ("android_input_permission_tip1", "为了让远程设备通过鼠标或触屏控制您的安卓设备，您需要允许 RustDesk 使用\"无障碍\"服务。"),'''),
]

# ---------------------------------------------------------------- 10b. 整个换掉的图片文件
#
# （文件，说明，官方那份的 SHA-256，新文件的内容）。官方那份对不上就报错停下。
# 启动小窗里的文字：同样是 96x32，青绿色底上白色的“正在加载...”（用思源黑体画的）。
BINARY = [
    (PK_LABEL, "启动小窗：文字换成“正在加载...”",
     "fd359b0f3af18dc810d81aae036358c9b6c80b9d7a74612524c89c27ed5ce9b5",
     """
iVBORw0KGgoAAAANSUhEUgAAAGAAAAAgCAIAAABiouoDAAAGTklEQVR4Xu2Ze0xTVxzHf7e3LS2Up61AZYA8qqiIoqCIIiiC
4hDn5tBsMtyYKOpmdOrUvXVTx5xDzSaLOBPFIUqCAzPB6Qahk8kEBBRCEJBCW6BAH/T9uEu5ekVWkFKWZUs/f517el6/7/2e
3zltEdr+nWBleEhWcUbGKpBVIMuwOsjqIMuwOsjqIMv4bziIhCAkBLEs0jEyzgLFcKb+mrp95FCc6PTybTspKDr6JR+NW/VR
9HKi/b0de8O9fVJCwzisiaMfZGyQTXZLX5mwYsq0kUf8s70tOTd7SJuEaYFNom5sxJ4UFA1ynzS4jS2Fak+zITqpdTqxUgkA
CdMD08IWAYDvBKbeYAjzmgwAqXk5BgxDAMRKZdFbW1ZknW7o7hxxQoswLVBWRXnBg7rBAx9avrJOKMypvktUSlQqAKBRKIeX
xxOVLwfOquLzjsev+fuiPiy+ptbpXGxtWXYMAGDZ2Rkwo0oSpSppTujx+JeILoX199deOAsAJc1N9Z3G4PdELlVotae4pQAg
kEk1Bj0FRa/UVjvR6bPYk/4FgRq6OhvgmdfSq1C09PaUtjwcEjmGYT0KOV4Z4z9VJO/ntraYfGUGDJvpzi7bsgP/tHnvx3gh
6dIFALhcU5106TwAbF2wKNLHHwDc7B1SQsPwNv5MllavfzVoNv7IsmNsCA4J9/YxPtjDZJcJLb09FvlkeEw7CIeEIPhLHgG1
TnfoZhEAONLom+eHb8u/kn+/BgCoKJr7+sbk3Gx8s+DcbefRD+ziMCeWbnnX7eABALjx9ladQW9yfJ1B3y3vB4AQD89eheJ6
Yz3RTKJS6jEM/xQANHrTI4wLwybpQHd27ydHRj9H+sqEOqHg6oNaQtxYToAN2cQLcKDRJKrHqlFRVDtMeCK5vKylmdva7O7g
yJP0cVuNZW5rc3FjQ51QUM1vzyzn0imU7v7+Dol49Os0l5EcNIQ3Q+ZH+08hKlPzclr7evHHN+aEbggOmfH1Yex5jhvwGo2w
FZVMHk4gADgSt4rt4ODp5EwmkY69+DhJVfM7hDKZK8MeQZDN8xamXLlobsxmYYZAFby2wvqnmbtPqcBnSgwKPrV6LQC0iftW
T5+5e/ESAEAGri0FyZvw+LMqys9WlOPt2Q6OQpkUL9PIZPXwGyT+h8wzr6y/XFP95W+/FKWkxZ/7XqXVAsA74Ytnsz0iJvti
gP3+yHTKGy/MEKhWyM+tqRoy8TxP78w1iQeuFx6NWwUAf/Ba9/1cgOeggo2pn98q7lMYdXwk7iM6clgTm3pE+COdTFHrjDGb
JMqXsy4oOL3k5nsRSxZ6++xaFKXR6282NTaKuhKDgndGRJ25c/u5WdJCzBDIJBW8RxGnM0RyOS6QQCoVSI3uoA1kn/K21k6Z
bEjHuR6ePz65LthRbRQDpjCJRKXI4JboMQzPZVQyGUEQlITUCPgz3dlSlWpDjvHg+0exVCADhtUI+GwHx1Gu0olOX+DlnZqX
g29DRxpNOnCfMkllR3tlRzt+nu5fEnO+ssLBhkZBSSKFXKnVZnBLpCpVhI9fk6ibL5WgJBKKIMSJRqNQ8P2IX9aIsrlYKpC5
JAWHVvE72gZ2HMuOQUFR0cBpPd3V7YOlscZD/QVPjc6YthAEyV6f5MqwZ9ox8LtlQfKmdom4rOXha7NDqCg6w9UdAGI5U72c
nM9XVhQmp/oxmQHHvtDp9fuilr0ftSz82+N1QsHgsrmrBTAlUICr2zfxaxhUKgVFi1LS8EFnuLlPYbkOPsUAYPe1/BoBn5gV
QRA8SOO4JOMFYsfCSLlGg9d8VXrLmW67JzJ6a36uH5M139NrFtuDJxbL1GoAsCGTmbZ2AMCg2vTqjGkLw7CCB3U9CjlfKhHK
pLz9n809ka7Qag/GxEX7cRZnnriRkrZtQUSkj19e7T3jjVytlKpU+DHar1H3q9W4mwaXx4AJB3X1y7Lu3B7NWIInhxEBg/r0
K1VGWQkCCFGDAPi6MIsa63+6X+vtMmF90ByNXr/96mUA4EslF6vvfnGrGACW+nMCWG74gESqIiFIV78MA/Bycp7n6R2b9R1P
3JeYfe7TmLj6rs4qvnEbrss+RyzjJLf05MD3EoBnymMAsf7tMzLj/HPH/w+rQFYHWYbVQVYHWYbVQVYHWYbVQc/hLylajvT9
NPkoAAAAAElFTkSuQmCC
"""),
]

# ---------------------------------------------------------------- 10c. 新增的源码文件（版本 10）
#
# src/zy_link.rs 和服务器程序里的是同一个文件（服务器的在 zydesk_server.py 里）。
NEW_FILES = {
    "src/zy_link.rs": r'''//! Carries a session over UDP, on top of the KCP code the direct connections already use. It is made
//! for lines that lose packets, long ones and short ones. KCP keeps the order and confirms what
//! arrived; this file decides when to send and what to send again:
//!
//! - the amount on the way and the pace follow what the line really delivers, so that a narrow
//!   line is filled but not flooded and the program is held back before seconds of pictures pile up;
//! - a packet counts as lost once packets sent clearly later have arrived, not after a fixed wait,
//!   so that a line that merely became slower is not loaded with everything twice;
//! - repair packets come along with the data, from which the other end rebuilds what was lost
//!   without another round trip. Each of them covers everything sent lately: lines between
//!   continents lose several packets in a row, and then those that come with the next pictures still
//!   help. How many are sent follows from what the other end reports and from the room on the line;
//! - on a short line the other end asks at once for what is missing all the same.
//!
//! On the wire this is plain KCP: the other end may be a version without this file. That one gets
//! plain second copies instead of repair packets, which it would not know. The first versions of
//! this file know only repair packets for small groups of packets, and get those; they take no
//! notice of anything newer, and send no reports, by which they are recognized.
//!
//! The client and the server program each use their own part of this file.
#![allow(dead_code)]

use hbb_common::{
    anyhow::{anyhow, bail},
    bytes::{Buf, Bytes, BytesMut},
    log,
    tokio::{
        self,
        io::{AsyncRead, AsyncWrite, AsyncWriteExt, ReadBuf, ReadHalf, WriteHalf},
        net::UdpSocket,
        sync::{mpsc, Notify},
        time::{sleep, sleep_until, timeout, Duration, Instant},
    },
    ResultType,
};
use kcp_sys::{
    endpoint::{ConnId, KcpEndpoint},
    ffi_safe::KcpConfig,
    packet_def::KcpPacket,
    stream::KcpStream,
};
use std::{
    collections::{HashMap, VecDeque},
    io,
    net::SocketAddr,
    pin::Pin,
    sync::{
        atomic::{AtomicBool, Ordering},
        Arc, Mutex, MutexGuard,
    },
    task::{Context, Poll, Waker},
};

/// What the KCP library puts in front of KCP's own segments; byte 12 holds its flags.
pub const HEADER_LEN: usize = 14;
const FLAG_SYN: u8 = 1;
const FLAG_ACK: u8 = 2;
const FLAG_DATA: u8 = 8;
/// Answers the library makes by sending back what it got, byte 13 included.
const FLAG_RST: u8 = 16;
const FLAG_PONG: u8 = 64;
/// Not one of the library's: a repair packet, meant for this file at the other end.
const FLAG_REPAIR: u8 = 128;
/// Byte 13 is unused by the library. This file says there that it knows repair packets, and with
/// the lower bits how many percent of the packets sent to it are lost.
const KNOWS_REPAIR: u8 = 128;
/// KCP's own header: conv 4, command 1, fragment 1, window 2, time 4, number 4, expected 4, length 4.
const SEGMENT_HEADER_LEN: usize = 24;
const CMD_PUSH: u8 = 81;
const CMD_ACK: u8 = 82;
const MSS: u64 = 1176;
const DATAGRAM_LEN: usize = HEADER_LEN + SEGMENT_HEADER_LEN + MSS as usize;

/// KCP keeps at most 1024 segments; staying below leaves room for partly filled ones.
const MAX_KEPT: u64 = 960;
const MAX_WINDOW: u64 = 900 * MSS;
const MIN_WINDOW: u64 = 16 * MSS;
/// A round trip below this makes a line a short one.
const SHORT: Duration = Duration::from_millis(60);
/// How long the repair packets may take before the other end is asked for what is missing, how often
/// it is asked, and for how many packets at once.
const ASK_AFTER: Duration = Duration::from_millis(3);
const ASK_TIMES: u8 = 3;
const ASK_FOR: usize = 64;
/// Repair packets come along as if at least this share were lost.
const LEAST_LOSS: f64 = 0.005;
/// While nothing gets through, a short line is tried again at least this often.
const TRY_AGAIN: Duration = Duration::from_millis(100);
/// A line that is not full is empty again between two pictures: some round trips within this time
/// are as quick as ever, give or take `NOISE`.
const LATELY: Duration = Duration::from_millis(150);
const NOISE: Duration = Duration::from_millis(5);
const PATIENCE: Duration = Duration::from_millis(300);
const FIRST_WAIT: Duration = Duration::from_secs(4);
const MOST_WAIT: Duration = Duration::from_secs(60);
/// Timers can be 16 ms late on Windows; what was due meanwhile goes out at once.
const CATCH_UP: Duration = Duration::from_millis(20);
/// The other end confirms in batches every 10 ms, and a second copy comes `COPY_DELAY` later.
const REORDER: Duration = Duration::from_millis(25);
const COPY_DELAY: Duration = Duration::from_millis(12);
const EXTRA_BURST: f64 = 48.0 * 1024.0;
/// On a short line repair packets may also take this part of what is sent.
const EXTRA_PART: f64 = 0.4;
/// Segments that share their repair packets, and what stands in front of a repair packet's data:
/// first number 4, how many segments 1, which repair packet 1, window 2, time 4, expected 4.
const MAX_GROUP: usize = 12;
const REPAIR_HEAD_LEN: usize = 16;
/// Segments remembered to rebuild others of their group from.
const REMEMBERED: u32 = 128;
/// Not a number of segments, but other kinds of the same packet: a report on what came in, and a
/// repair packet that covers what was sent within `SPAN`, up to `MOST_COVERED` segments; how many
/// there are stands in front of its data.
const REPORT: u8 = 254;
const COVERS: u8 = 255;
const SPAN: Duration = Duration::from_millis(150);
const MOST_COVERED: u32 = 96;
/// While nothing new is sent, some more follow this long after the last segment.
const LATER: [Duration; 3] =
    [Duration::from_millis(20), Duration::from_millis(45), Duration::from_millis(80)];
/// As long as less than this is lost, one for this time is enough, and on a short line for this.
const CLEAN: f64 = 0.001;
const SELDOM: Duration = Duration::from_millis(12);
const SELDOM_SHORT: Duration = Duration::from_millis(100);
/// How often the other end is told how it goes, and what counts as a long wait for a lost segment.
const REPORT_EVERY: Duration = Duration::from_millis(200);
const LONG_WAIT: Duration = Duration::from_millis(30);
/// Every so often there may be a few more repair packets on a line that is not full.
const ROOM_EVERY: Duration = Duration::from_millis(500);
const RTT_MIN_AGE: Duration = Duration::from_secs(10);
const RTT_NEAR: Duration = Duration::from_millis(8);
/// Every other second both ends ask each other for a sign of life. This much silence means that
/// the other end, or the way to it, is gone.
const SILENCE: Duration = Duration::from_secs(10);
const REPORT_TO_LOG: Duration = Duration::from_secs(60);
/// How long a stream that was let go may take to deliver what was written to it.
const LINGER: Duration = Duration::from_secs(5);

#[derive(Clone, Copy, Debug)]
pub struct Limits {
    /// Bytes per second that repair packets and second copies may use.
    pub extra: f64,
    /// And this part of the data besides.
    pub extra_part: f64,
    /// Bytes that may be on the way before anything is known about the line.
    pub first_window: u64,
    /// Send the packets that open the connection twice.
    pub greet_twice: bool,
}

/// For a computer that controls or is controlled: its line is its own.
pub const CLIENT: Limits = Limits {
    extra: 250_000.0,
    extra_part: 0.5,
    first_window: 112 * 1024,
    greet_twice: true,
};

#[derive(Clone, Copy, PartialEq)]
enum State {
    /// KCP has numbered it but its datagram never got here; KCP offers it again by itself.
    Unseen,
    OnTheWay,
    Lost,
    Arrived,
}

struct Sent {
    /// Header and data as KCP wrote them.
    segment: Bytes,
    at: Instant,
    times: u32,
    state: State,
    /// What had been delivered when it left, to tell the rate once it arrives.
    delivered: u64,
    delivered_at: Instant,
    first_sent_at: Instant,
    app_limited: bool,
}

impl Sent {
    fn unseen(now: Instant) -> Self {
        Self {
            segment: Bytes::new(),
            at: now,
            times: 0,
            state: State::Unseen,
            delivered: 0,
            delivered_at: now,
            first_sent_at: now,
            app_limited: true,
        }
    }

    fn len(&self) -> u64 {
        self.segment.len().saturating_sub(SEGMENT_HEADER_LEN) as u64
    }
}

struct Control {
    // From the program, not yet given to KCP.
    queue: VecDeque<Bytes>,
    queued: u64,
    writer: Option<Waker>,
    closing: bool,
    finished: bool,
    dead: bool,

    // Given to KCP.
    handed: u64,
    emitted: u64,
    sent: VecDeque<Sent>,
    first_sn: u32,
    next_sn: u32,
    lost: VecDeque<u32>,
    on_the_way: u64,
    last_sent_at: Instant,
    tail_probes: u32,
    /// When the latest sent packet that is known to have arrived left here.
    newest_arrived: Option<Instant>,

    // What a segment sent again must carry: the current state of the opposite direction.
    header: [u8; HEADER_LEN],
    expected_out: [u8; 4],
    window_out: [u8; 2],
    clock: (u32, Instant),
    /// Free segments at the other end, now and at most: the difference waits there to be read.
    peer_free: u64,
    peer_free_max: u64,
    peer_free_at: Instant,

    // What the line delivers.
    delivered: u64,
    delivered_at: Instant,
    /// When the segment confirmed last was sent.
    first_sent_at: Instant,
    app_limited_until: u64,
    hello_at: Option<Instant>,
    srtt: Option<Duration>,
    rttvar: Duration,
    rtt_min: Option<Duration>,
    rtt_min_at: Instant,
    rtt_probe: Option<(Instant, Option<Duration>)>,
    /// The quickest round trip since that moment, and in the same time before it.
    lately: (Instant, Duration, Duration),
    /// See `see_whether_easy`.
    easy: bool,
    easy_again: Instant,
    easy_wait: Duration,
    full_since: Option<Instant>,
    /// (round, bytes per second), highest first.
    rates: VecDeque<(u64, f64)>,
    round: u64,
    round_ends: u64,
    full_rate: f64,
    full_rounds: u32,
    filled: bool,
    phase: usize,
    phase_at: Instant,
    next_send: Instant,

    // Losses and second copies.
    counted_since: Instant,
    counted_sent: u32,
    counted_lost: u32,
    lossy: bool,
    loss: f64,
    /// The opposite direction: numbers that came in at first try, and those that were missing then.
    next_in: u32,
    came_in: u32,
    missed_in: u32,
    loss_in: f64,
    /// What the other end says about this direction, once it has shown that it can.
    told_loss: Option<f64>,
    /// What has not come in yet although something later has: number, when to ask for it, and how
    /// often that has been done.
    missing: VecDeque<(u32, Instant, u8)>,

    // Repair packets.
    group_from: u32,
    remembered: HashMap<u32, Bytes>,
    repairs: VecDeque<Repairs>,
    rebuilt: u64,

    // Repair packets that cover everything sent lately, on the way out.
    /// The last report from the other end, which thereby says that it knows them.
    told: Option<Report>,
    /// So many times the usual number of them, and when that was changed last.
    care: f64,
    care_at: Instant,
    /// The most that do not fill the line, when that was changed last, and when it was full.
    room: f64,
    room_at: Instant,
    full_at: Option<Instant>,
    /// How many are due, segments that have none yet, when the last one was sent, and how many
    /// times some more have followed since the last segment.
    due: f64,
    bare: u32,
    covered_at: Instant,
    later: usize,
    number: u8,
    /// When segments were sent for the first time: number of the first one at that moment.
    history: VecDeque<(Instant, u32)>,
    // And on the way in.
    puzzle: repair::Puzzle,
    /// The front part of the latest one.
    repair_head: Bytes,
    /// What has not come in yet although something later has, and since when.
    gaps: HashMap<u32, Instant>,
    /// How often something had to wait long for a lost segment, and when that was the last time.
    waits: u16,
    waited_at: Instant,
    longest: Duration,
    /// When to report next, as soon as there is something to report.
    report_at: Instant,
    news: bool,

    extra_budget: f64,
    extra_budget_at: Instant,
    limits: Limits,
}

/// What one end tells the other about the segments that come in.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
struct Report {
    /// The part of them that is lost on the way.
    loss: f64,
    waits: u16,
}

/// Repair packets that wait for enough of their group to arrive.
struct Repairs {
    from: u32,
    count: usize,
    packets: Vec<(u8, Bytes)>,
}

enum Step {
    /// A piece for KCP.
    Hand(BytesMut),
    /// A datagram of lost segments, and whether a second copy should follow.
    Again(BytesMut, bool),
    Wait(Option<Instant>),
    Finish,
}

impl Control {
    fn new(limits: Limits) -> Self {
        let now = Instant::now();
        Self {
            queue: VecDeque::new(),
            queued: 0,
            writer: None,
            closing: false,
            finished: false,
            dead: false,
            handed: 0,
            emitted: 0,
            sent: VecDeque::new(),
            first_sn: 0,
            next_sn: 0,
            lost: VecDeque::new(),
            on_the_way: 0,
            last_sent_at: now,
            tail_probes: 0,
            newest_arrived: None,
            header: [0; HEADER_LEN],
            expected_out: [0; 4],
            window_out: [0; 2],
            clock: (0, now),
            peer_free: 0,
            peer_free_max: 0,
            peer_free_at: now,
            delivered: 0,
            delivered_at: now,
            first_sent_at: now,
            app_limited_until: 0,
            hello_at: None,
            srtt: None,
            rttvar: Duration::ZERO,
            rtt_min: None,
            rtt_min_at: now,
            rtt_probe: None,
            lately: (now, Duration::ZERO, Duration::ZERO),
            easy: false,
            easy_again: now,
            easy_wait: FIRST_WAIT,
            full_since: None,
            rates: VecDeque::new(),
            round: 0,
            round_ends: 0,
            full_rate: 0.0,
            full_rounds: 0,
            filled: false,
            phase: 0,
            phase_at: now,
            next_send: now,
            counted_since: now,
            counted_sent: 0,
            counted_lost: 0,
            lossy: false,
            loss: 0.0,
            next_in: 0,
            came_in: 0,
            missed_in: 0,
            loss_in: 0.0,
            told_loss: None,
            missing: VecDeque::new(),
            group_from: 0,
            remembered: HashMap::new(),
            repairs: VecDeque::new(),
            rebuilt: 0,
            told: None,
            care: 2.0,
            care_at: now,
            room: 0.4,
            room_at: now,
            full_at: None,
            due: 0.0,
            bare: 0,
            covered_at: now,
            later: LATER.len(),
            number: 0,
            history: VecDeque::new(),
            puzzle: Default::default(),
            repair_head: Bytes::new(),
            gaps: HashMap::new(),
            waits: 0,
            waited_at: now,
            longest: Duration::ZERO,
            report_at: now,
            news: false,
            extra_budget: EXTRA_BURST,
            extra_budget_at: now,
            limits,
        }
    }

    fn rate(&self) -> f64 {
        self.rates.front().map_or(0.0, |r| r.1)
    }

    /// Whether what is sent now tells nothing about how much the line carries: there was nothing more
    /// to send, or this is the first after a pause. Small pictures with pauses in between would make a
    /// quick line look slow, and the next big one would be sent as slowly as that.
    fn app_limited(&self) -> bool {
        self.app_limited_until > 0 && self.delivered <= self.app_limited_until
    }

    fn short(&self) -> bool {
        self.rtt_min.map_or(false, |rtt| rtt < SHORT)
    }

    /// Whether the repair packets come along until it turns out that they fill the line. For an
    /// older version at the other end that is tried again after a while, each time a longer one.
    fn see_whether_easy(&mut self, now: Instant) {
        let quickest = self.lately.1.min(self.lately.2);
        let rtt = self.rtt_min.unwrap_or_default();
        let full = quickest > rtt + NOISE.max(rtt / 12);
        if self.told.is_some() {
            // Their number can be chosen, so it goes down as soon as the round trip gets longer,
            // and up again little by little. What was changed shows a round trip later.
            let since = now.saturating_duration_since(self.room_at);
            if full && since > self.srtt.unwrap_or_default() + LATELY {
                self.room = (self.share() * 0.5).max(0.05);
                self.room_at = now;
                self.full_at = Some(now);
            } else if !full && since > ROOM_EVERY {
                let lately_full =
                    self.full_at.map_or(false, |at| now.saturating_duration_since(at) < MOST_WAIT);
                self.room = (self.room * 1.25).min(if lately_full { 0.5 } else { 1.5 });
                self.room_at = now;
            }
        }
        if !full {
            self.full_since = None;
            self.easy = self.easy || now >= self.easy_again;
        } else {
            let since = *self.full_since.get_or_insert(now);
            // A radio link that pauses for a moment looks the same, but not for so long.
            if self.easy && now.saturating_duration_since(since) > PATIENCE {
                self.easy = false;
                let long_ago = now.saturating_duration_since(self.easy_again) > MOST_WAIT;
                self.easy_wait = if long_ago { FIRST_WAIT } else { (self.easy_wait * 2).min(MOST_WAIT) };
                self.easy_again = now + self.easy_wait;
            }
        }
    }

    /// How much later than a missing packet another one must have been sent, and arrived, before
    /// the missing one counts as lost.
    fn slack(&self) -> Duration {
        match self.rtt_min {
            Some(rtt) if rtt < SHORT => (rtt / 4).max(Duration::from_millis(5)),
            _ => REORDER.max(self.srtt.unwrap_or_default() / 8),
        }
    }

    /// In the network, or given to KCP and about to be.
    fn pipe(&self) -> u64 {
        self.on_the_way + self.handed.saturating_sub(self.emitted)
    }

    /// Arrived, but not read by the program there yet, as far as the last confirmation tells.
    /// With nothing on the way no further one will come, so after a while it is taken as read:
    /// the next piece brings a new answer.
    fn waiting_at_peer(&self, now: Instant) -> u64 {
        if self.pipe() == 0 && now >= self.ask_peer_at() {
            return 0;
        }
        self.peer_free_max.saturating_sub(self.peer_free) * MSS
    }

    fn ask_peer_at(&self) -> Instant {
        self.peer_free_at + self.srtt.unwrap_or_default().max(REORDER) + REORDER
    }

    fn window(&self) -> u64 {
        let (Some(rtt), true) = (self.rtt_min, self.rate() > 0.0) else {
            return self.limits.first_window;
        };
        // What the line holds when it is just full.
        let holds = self.rate() * (rtt + Duration::from_millis(10)).as_secs_f64();
        let gain = match (&self.rtt_probe, self.filled) {
            (Some(_), _) => return ((holds * 0.5) as u64).clamp(4 * MSS, MAX_WINDOW),
            (None, true) => 1.5,
            (None, false) => 2.5,
        };
        ((holds * gain) as u64 + 4 * MSS).clamp(MIN_WINDOW, MAX_WINDOW)
    }

    fn pace(&self) -> f64 {
        const CYCLE: [f64; 8] = [1.25, 0.75, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0];
        let rtt = self.rtt_min.or(self.srtt).unwrap_or(Duration::from_millis(100));
        let first = self.limits.first_window as f64 / rtt.as_secs_f64().max(0.01);
        if self.rate() == 0.0 {
            return first * 2.0;
        }
        if self.filled {
            self.rate() * CYCLE[self.phase]
        } else {
            (self.rate() * 2.5).max(first)
        }
        .max(32.0 * 1024.0)
    }

    fn may_accept(&self, now: Instant) -> bool {
        let ahead = ((self.rate() * 0.1) as u64).clamp(16 * 1024, 256 * 1024);
        self.queued + self.pipe() + self.waiting_at_peer(now) < self.window() + ahead
    }

    fn take_writer(&mut self, now: Instant) -> Option<Waker> {
        if self.writer.is_some() && (self.dead || self.may_accept(now)) {
            return self.writer.take();
        }
        None
    }

    fn tail_probe_at(&self) -> Option<Instant> {
        if self.on_the_way == 0 {
            return None;
        }
        let wait = match self.srtt {
            Some(srtt) if self.short() => {
                srtt + (self.rttvar * 4).max(Duration::from_millis(12)) + self.slack()
            }
            Some(srtt) => srtt + (self.rttvar * 4).max(Duration::from_millis(20)) + REORDER,
            None => Duration::from_millis(600),
        };
        // A line that was interrupted for half a second must not stay silent for the same time
        // again afterwards, so this goes on at the same pace.
        let next = wait * (1 << self.tail_probes.saturating_sub(1).min(4));
        Some(self.last_sent_at + next.min(wait.max(TRY_AGAIN)))
    }

    /// What to do now, or when to ask again.
    fn next_step(&mut self, now: Instant) -> Step {
        if self.dead {
            return Step::Finish;
        }
        if let Some((until, best)) = self.rtt_probe {
            if now >= until {
                self.rtt_probe = None;
                self.rtt_min = best.or(self.rtt_min);
                self.rtt_min_at = now;
            }
        }
        let mut again_at = self.rtt_probe.as_ref().map(|p| p.0);
        let mut sooner = |t: Option<Instant>| {
            again_at = match (again_at, t) {
                (Some(a), Some(b)) => Some(a.min(b)),
                (a, b) => a.or(b),
            }
        };
        // Nothing sent later can tell that the last packets were lost: after a while, ask by
        // sending the oldest of them again.
        if let Some(at) = self.tail_probe_at() {
            if now >= at {
                self.tail_probes += 1;
                if let Some(i) = self.sent.iter().position(|s| s.state == State::OnTheWay) {
                    self.mark_lost(i);
                }
            } else {
                sooner(Some(at));
            }
        }
        if self.queue.is_empty() {
            self.app_limited_until = (self.delivered + self.pipe()).max(1);
        }
        let paced = now < self.next_send;
        if !self.lost.is_empty() && self.on_the_way < self.window() {
            if !paced {
                if let Some(datagram) = self.send_again(now) {
                    let copy = self.spare(datagram.len(), now);
                    return Step::Again(datagram, copy);
                }
            } else {
                sooner(Some(self.next_send));
            }
        }
        if self.queue.is_empty() {
            if self.closing && !self.finished {
                self.finished = true;
                return Step::Finish;
            }
            return Step::Wait(again_at);
        }
        // KCP keeps no more than 1024 segments behind the oldest one missing at the other end.
        let kept = self.sent.len() as u64 + self.handed.saturating_sub(self.emitted) / MSS;
        if kept >= MAX_KEPT || self.pipe() + self.waiting_at_peer(now) >= self.window() {
            if self.pipe() == 0 {
                sooner(Some(self.ask_peer_at()));
            }
            return Step::Wait(again_at);
        }
        if paced {
            sooner(Some(self.next_send));
            return Step::Wait(again_at);
        }
        // Two milliseconds of the line, so that a fast one is not served in crumbs.
        let size = ((self.rate() * 0.002) as u64 / MSS).clamp(4, 32) as usize * MSS as usize;
        let mut chunk = BytesMut::with_capacity(size.min(self.queued as usize));
        while chunk.len() < size {
            let Some(front) = self.queue.front_mut() else {
                break;
            };
            let n = front.len().min(size - chunk.len());
            chunk.extend_from_slice(&front[..n]);
            front.advance(n);
            if front.is_empty() {
                self.queue.pop_front();
            }
        }
        self.queued -= chunk.len() as u64;
        self.handed += chunk.len() as u64;
        self.spend(chunk.len(), now);
        Step::Hand(chunk)
    }

    fn spend(&mut self, n: usize, now: Instant) {
        let from = self.next_send.max(now.checked_sub(CATCH_UP).unwrap_or(now));
        self.next_send = from + Duration::from_secs_f64(n as f64 / self.pace());
    }

    /// Whether the line can take `n` bytes beyond what is needed: only one that loses packets, or an
    /// easy one, and only if it is far from full. `share` sees to that by itself.
    fn spare(&mut self, n: usize, now: Instant) -> bool {
        let since = now.saturating_duration_since(self.extra_budget_at).as_secs_f64();
        self.extra_budget_at = now;
        self.extra_budget = (self.extra_budget + since * self.limits.extra).min(EXTRA_BURST);
        let room = self.told.is_some()
            || (self.lossy || self.easy) && self.pipe() <= self.window() * 3 / 4;
        if !room || self.extra_budget < n as f64 {
            return false;
        }
        self.extra_budget -= n as f64;
        true
    }

    /// The repair packets for the segments sent since the last ones, once a group is complete or
    /// nothing follows for now.
    fn repair_packets(&mut self, now: Instant) -> Vec<BytesMut> {
        let count = self.next_sn.wrapping_sub(self.group_from) as usize;
        let more = !self.queue.is_empty() || self.handed > self.emitted;
        if self.told.is_some() {
            self.group_from = self.next_sn;
            // At least one behind every picture, so that a single loss is made good at once.
            let clean = self.told.map_or(false, |t| t.loss < CLEAN);
            let seldom = if self.short() { SELDOM_SHORT } else { SELDOM };
            let one = self.bare > 0
                && !more
                && !(clean && now.saturating_duration_since(self.covered_at) < seldom);
            let n = (self.due as usize).max(one as usize);
            self.due = (self.due - n as f64).max(0.0);
            return self.cover(n, now);
        }
        if count == 0 || count < MAX_GROUP && more {
            return Vec::new();
        }
        let from = std::mem::replace(&mut self.group_from, self.next_sn);
        let wanted = self.lossy || self.easy;
        let Some(loss) = self.told_loss.filter(|_| wanted && count <= MAX_GROUP) else {
            return Vec::new();
        };
        let data: Vec<Bytes> = (0..count)
            .filter_map(|i| {
                let i = from.wrapping_add(i as u32).wrapping_sub(self.first_sn) as usize;
                self.sent.get(i).filter(|s| s.times > 0).map(|s| s.segment.slice(SEGMENT_HEADER_LEN..))
            })
            .collect();
        if data.len() != count {
            return Vec::new();
        }
        let len = data.iter().map(|d| d.len()).max().unwrap_or(0) + 2;
        let want = repair::how_many(count, len, loss.max(LEAST_LOSS), self.short());
        let time = self.time_out(now);
        let mut packets = Vec::with_capacity(want);
        for which in 0..want {
            if !self.spare(HEADER_LEN + REPAIR_HEAD_LEN + len, now) {
                break;
            }
            let mut out = BytesMut::with_capacity(HEADER_LEN + REPAIR_HEAD_LEN + len);
            out.extend_from_slice(&self.header);
            out[12] = FLAG_REPAIR;
            out.extend_from_slice(&from.to_le_bytes());
            out.extend_from_slice(&[count as u8, which as u8]);
            out.extend_from_slice(&self.window_out);
            out.extend_from_slice(&time);
            out.extend_from_slice(&self.expected_out);
            out.extend_from_slice(&repair::encode(&data, which as u8, len));
            packets.push(out);
        }
        packets
    }

    /// How many repair packets a segment gets.
    fn share(&self) -> f64 {
        let loss = self.told.map_or(0.0, |t| t.loss);
        let usual = if loss >= CLEAN {
            0.12 + 2.5 * loss
        } else if self.short() {
            // A lost packet is sent again before anyone notices.
            0.03
        } else {
            0.08
        };
        (usual * self.care).min(self.room)
    }

    /// `n` repair packets, each of which covers everything sent lately.
    fn cover(&mut self, n: usize, now: Instant) -> Vec<BytesMut> {
        while self.history.front().map_or(false, |h| now.saturating_duration_since(h.0) > SPAN) {
            self.history.pop_front();
        }
        let Some(&(_, oldest)) = self.history.front().filter(|_| n > 0) else {
            return Vec::new();
        };
        let many = self.next_sn.wrapping_sub(oldest).min(MOST_COVERED).min(self.sent.len() as u32);
        let mut from = self.sent.len() - many as usize;
        // KCP has numbered it but it never got here, so its data is not known.
        if let Some(i) = self.sent.range(from..).rposition(|s| s.state == State::Unseen) {
            from += i + 1;
        }
        // What has arrived already need not stand in front.
        while self.sent.get(from).map_or(false, |s| s.state == State::Arrived) {
            from += 1;
        }
        let data: Vec<Bytes> =
            self.sent.range(from..).map(|s| s.segment.slice(SEGMENT_HEADER_LEN..)).collect();
        let Some(len) = data.iter().map(|d| d.len()).max().map(|len| len + 2) else {
            return Vec::new();
        };
        let first = self.first_sn.wrapping_add(from as u32);
        let time = self.time_out(now);
        let mut packets = Vec::with_capacity(n);
        for _ in 0..n {
            if !self.spare(HEADER_LEN + REPAIR_HEAD_LEN + 1 + len, now) {
                break;
            }
            self.number = (self.number + 1) % 128;
            let mut out = BytesMut::with_capacity(HEADER_LEN + REPAIR_HEAD_LEN + 1 + len);
            out.extend_from_slice(&self.header);
            out[12] = FLAG_REPAIR;
            out.extend_from_slice(&first.to_le_bytes());
            out.extend_from_slice(&[COVERS, self.number]);
            out.extend_from_slice(&self.window_out);
            out.extend_from_slice(&time);
            out.extend_from_slice(&self.expected_out);
            out.extend_from_slice(&[data.len() as u8]);
            out.extend_from_slice(&repair::sum(self.number, first, &data, len));
            packets.push(out);
            self.bare = 0;
            self.covered_at = now;
        }
        packets
    }

    /// When some more repair packets are due although nothing new was sent.
    fn later_at(&self) -> Option<Instant> {
        let wait = LATER.get(self.later)?;
        let (last, _) = self.history.back()?;
        (self.told.is_some() && self.on_the_way > 0).then(|| *last + *wait)
    }

    fn report_due(&self) -> Option<Instant> {
        (self.news && self.told_loss.is_some()).then_some(self.report_at)
    }

    /// When to call `extras` next.
    fn extras_at(&self) -> Option<Instant> {
        match (self.later_at(), self.report_due()) {
            (Some(a), Some(b)) => Some(a.min(b)),
            (a, b) => a.or(b),
        }
    }

    /// What has to be sent although there is nothing new: some more repair packets for the last
    /// segments, and the report to the other end.
    fn extras(&mut self, now: Instant) -> Vec<BytesMut> {
        let mut out = Vec::new();
        if self.later_at().map_or(false, |at| at <= now) {
            self.later += 1;
            let lately = self.history.len().min(32) as f64;
            out = self.cover((self.share() * lately * 0.5).ceil() as usize, now);
        }
        if self.report_due().map_or(false, |at| at <= now) {
            self.news = false;
            self.report_at = now + REPORT_EVERY;
            let mut report = BytesMut::with_capacity(HEADER_LEN + REPAIR_HEAD_LEN + 4);
            report.extend_from_slice(&self.header);
            report[12] = FLAG_REPAIR;
            report.extend_from_slice(&[0; REPAIR_HEAD_LEN]);
            report[HEADER_LEN + 4] = REPORT;
            report.extend_from_slice(&((self.loss_in * 1e4).ceil() as u16).to_le_bytes());
            report.extend_from_slice(&self.waits.to_le_bytes());
            out.push(report);
        }
        out
    }

    fn on_report(&mut self, report: &[u8], now: Instant) {
        let word = |at: usize| u16::from_le_bytes([report[at], report[at + 1]]);
        if report.len() < 4 {
            return;
        }
        let report = Report { loss: word(0) as f64 / 1e4, waits: word(2) };
        let Some(before) = self.told.replace(report) else {
            self.care_at = now;
            return;
        };
        // Whatever is changed shows in the reports a round trip later.
        let since = now.saturating_duration_since(self.care_at);
        let more = report.waits.wrapping_sub(before.waits) as i16;
        if more > 0 && since > self.srtt.unwrap_or_default() + REPORT_EVERY * 2 {
            self.care = (self.care * 1.6).min(4.0);
            self.care_at = now;
        } else if since > Duration::from_secs(10) {
            self.care = (self.care * 0.85).max(1.0);
            self.care_at = now;
        }
    }

    /// KCP's clock, as far as its last datagram tells.
    fn time_out(&self, now: Instant) -> [u8; 4] {
        let since = now.saturating_duration_since(self.clock.1).as_millis() as u32;
        self.clock.0.wrapping_add(since).to_le_bytes()
    }

    /// Takes a repair packet in; returns the segments that can be rebuilt with it.
    fn on_repair(&mut self, datagram: Bytes, now: Instant) -> Vec<BytesMut> {
        let head = HEADER_LEN + REPAIR_HEAD_LEN;
        if datagram.len() < head + 2 {
            return Vec::new();
        }
        let from = u32::from_le_bytes([datagram[14], datagram[15], datagram[16], datagram[17]]);
        let (count, which) = (datagram[18] as usize, datagram[19]);
        match datagram[18] {
            0 => {
                self.on_asked(&datagram[head..], which as usize, now);
                return Vec::new();
            }
            REPORT => {
                self.on_report(&datagram[head..], now);
                return Vec::new();
            }
            COVERS => return self.on_cover(from, which, &datagram, now),
            _ => {}
        }
        if count > MAX_GROUP || which as usize >= repair::MOST {
            return Vec::new();
        }
        // Everything of an old group has long been sent again.
        if self.next_in.wrapping_sub(from) as i32 > REMEMBERED as i32 / 2 {
            return Vec::new();
        }
        match self.repairs.iter_mut().find(|r| r.from == from) {
            Some(r) if r.count == count && r.packets.iter().all(|p| p.0 != which) => {
                r.packets.push((which, datagram));
            }
            Some(_) => return Vec::new(),
            None => {
                if self.repairs.len() >= 32 {
                    self.repairs.pop_front();
                }
                self.repairs.push_back(Repairs { from, count, packets: vec![(which, datagram)] });
            }
        }
        self.rebuild(from, now)
    }

    /// Takes in a repair packet that covers a run of segments.
    fn on_cover(&mut self, from: u32, which: u8, datagram: &Bytes, now: Instant) -> Vec<BytesMut> {
        let head = HEADER_LEN + REPAIR_HEAD_LEN + 1;
        let many = datagram[head - 1] as u32;
        let after = from.wrapping_add(many);
        if many == 0 || many > MOST_COVERED || after.wrapping_sub(self.next_in) as i32 > 1024 {
            return Vec::new();
        }
        // It also tells that segments were sent of which nothing was seen yet.
        self.expect(after, now);
        let known: Vec<Option<Bytes>> =
            (0..many).map(|i| self.remembered.get(&from.wrapping_add(i)).cloned()).collect();
        let mut missing = (0..many).filter(|&i| known[i as usize].is_none()).peekable();
        if missing.peek().is_none()
            || missing.any(|i| !self.gaps.contains_key(&from.wrapping_add(i)))
        {
            // Nothing is missing, or some of it came in too long ago.
            return Vec::new();
        }
        self.repair_head = datagram.slice(..HEADER_LEN + REPAIR_HEAD_LEN);
        let found = self.puzzle.add(which, from, &known, &datagram[head..]);
        self.found(found, now)
    }

    /// Makes KCP's segments of what was worked out.
    fn found(&mut self, found: Vec<(u32, Vec<u8>)>, now: Instant) -> Vec<BytesMut> {
        let mut out = Vec::with_capacity(found.len());
        for (sn, data) in found {
            if self.gaps.contains_key(&sn) {
                out.push(kcp_segment(&self.repair_head, sn, &data));
                self.remembered.insert(sn, data.into());
                self.filled(sn, now);
                self.rebuilt += 1;
            }
        }
        out
    }

    /// Something up to this number was sent, so whatever has not come in yet is missing.
    fn expect(&mut self, up_to: u32, now: Instant) {
        while up_to.wrapping_sub(self.next_in) as i32 > 0 {
            self.missed_in += 1;
            if !self.remembered.contains_key(&self.next_in) {
                self.gaps.insert(self.next_in, now);
            }
            self.next_in = self.next_in.wrapping_add(1);
        }
    }

    /// A segment that was missing is there.
    fn filled(&mut self, sn: u32, now: Instant) {
        let Some(since) = self.gaps.remove(&sn) else {
            return;
        };
        let waited = now.saturating_duration_since(since);
        if waited > LONG_WAIT {
            // Several at once are one wait.
            if now.saturating_duration_since(self.waited_at) > LONG_WAIT {
                self.waits = self.waits.wrapping_add(1);
            }
            self.waited_at = now;
            self.longest = self.longest.max(waited);
        }
    }

    fn rebuild(&mut self, sn: u32, now: Instant) -> Vec<BytesMut> {
        let Some(at) = self.repairs.iter().position(|r| (sn.wrapping_sub(r.from) as usize) < r.count) else {
            return Vec::new();
        };
        let r = &self.repairs[at];
        let head = HEADER_LEN + REPAIR_HEAD_LEN;
        let known: Vec<Option<&[u8]>> = (0..r.count as u32)
            .map(|i| self.remembered.get(&r.from.wrapping_add(i)).map(|b| &b[..]))
            .collect();
        let missing = known.iter().filter(|k| k.is_none()).count();
        if missing > r.packets.len() {
            return Vec::new();
        }
        let packets: Vec<(u8, &[u8])> = r.packets.iter().map(|(which, d)| (*which, &d[head..])).collect();
        let (from, last) = (r.from, r.packets[r.packets.len() - 1].1.clone());
        let found = repair::decode(&known, &packets).unwrap_or_default();
        self.repairs.remove(at);
        let mut out = Vec::with_capacity(found.len());
        for (i, data) in found {
            let sn = from.wrapping_add(i as u32);
            out.push(kcp_segment(&last, sn, &data));
            self.remembered.insert(sn, data.into());
            self.missing.retain(|m| m.0 != sn);
            self.filled(sn, now);
            self.rebuilt += 1;
        }
        out
    }

    /// What can be rebuilt now that these segments have come in.
    fn solve(&mut self, datagram: &Bytes, now: Instant) -> Vec<BytesMut> {
        let mut out = Vec::new();
        for s in segments(datagram).filter(|s| s.cmd == CMD_PUSH) {
            out.append(&mut self.rebuild(s.sn, now));
            let found = self.puzzle.known(s.sn, &s.bytes[SEGMENT_HEADER_LEN..]);
            out.append(&mut self.found(found, now));
        }
        out
    }

    /// The question for what is missing, once it is time for it. It looks like a repair packet for
    /// no segments, which a version that does not know the question drops.
    fn ask(&mut self, now: Instant) -> Option<BytesMut> {
        if !self.missing.iter().any(|m| m.1 <= now) {
            return None;
        }
        // The answer takes a round trip; ask again if it does not come.
        let wait = self.srtt.unwrap_or(SHORT) + (self.rttvar * 2).max(Duration::from_millis(8));
        let mut out = BytesMut::with_capacity(HEADER_LEN + REPAIR_HEAD_LEN + 4 * ASK_FOR);
        out.extend_from_slice(&self.header);
        out[12] = FLAG_REPAIR;
        out.extend_from_slice(&[0; REPAIR_HEAD_LEN]);
        let mut n = 0;
        for m in self.missing.iter_mut().filter(|m| m.1 <= now).take(ASK_FOR) {
            out.extend_from_slice(&m.0.to_le_bytes());
            m.1 = now + wait;
            m.2 += 1;
            n += 1;
        }
        out[HEADER_LEN + 5] = n;
        self.missing.retain(|m| m.2 < ASK_TIMES);
        Some(out)
    }

    fn ask_at(&self) -> Option<Instant> {
        self.missing.iter().map(|m| m.1).min()
    }

    /// The other end asks for `n` segments. Those of which a copy is still under way are left alone.
    fn on_asked(&mut self, list: &[u8], n: usize, now: Instant) {
        if !self.short() {
            // On a long line the repair packets and the confirmations tell in time.
            return;
        }
        let under_way = self.rtt_min.unwrap_or_default() * 3 / 4;
        for sn in list.chunks_exact(4).take(n) {
            let sn = u32::from_le_bytes([sn[0], sn[1], sn[2], sn[3]]);
            let i = sn.wrapping_sub(self.first_sn) as usize;
            let gone = |s: &Sent| {
                s.state == State::OnTheWay && now.saturating_duration_since(s.at) >= under_way
            };
            if self.sent.get(i).map_or(false, gone) {
                self.mark_lost(i);
            }
        }
    }

    /// Looks at a datagram KCP wants to send. Returns what should really go out, and whether a
    /// second copy should follow. New data is noted; what KCP repeats on its own is left out,
    /// because repeating is decided here.
    fn on_output(&mut self, datagram: BytesMut, now: Instant) -> Option<(BytesMut, bool)> {
        self.header.copy_from_slice(&datagram[..HEADER_LEN]);
        if datagram[12] & FLAG_DATA == 0 || datagram.len() == HEADER_LEN {
            if datagram[12] & FLAG_SYN != 0 {
                self.hello_at.get_or_insert(now);
            }
            // The greeting of the side that calls goes out twice: it is tiny, and one that is
            // lost costs seconds. The other side answers what it gets, and no more.
            let greeting = datagram[12] & (FLAG_SYN | FLAG_ACK) != 0 && self.limits.greet_twice;
            return Some((datagram, greeting));
        }
        let datagram = datagram.freeze();
        let (mut out, mut has_new) = (BytesMut::with_capacity(datagram.len()), false);
        out.extend_from_slice(&datagram[..HEADER_LEN]);
        for s in segments(&datagram) {
            self.window_out.copy_from_slice(&s.bytes[6..8]);
            self.expected_out.copy_from_slice(&s.bytes[16..20]);
            if s.cmd == CMD_PUSH {
                self.clock = (s.time, now);
                let ahead = s.sn.wrapping_sub(self.next_sn) as i32;
                let i = s.sn.wrapping_sub(self.first_sn) as usize;
                if ahead > 2048 || ahead < 0 && self.sent.get(i).map_or(true, |e| e.state != State::Unseen) {
                    continue;
                }
                has_new = true;
                self.counted_sent += 1;
                if self.on_the_way == 0 {
                    // The pause before this must not count as slowness of the line.
                    self.delivered_at = now;
                    self.first_sent_at = now;
                }
                while self.sent.len() <= i {
                    self.sent.push_back(Sent::unseen(now));
                    self.next_sn = self.next_sn.wrapping_add(1);
                }
                self.sent[i] = Sent {
                    segment: datagram.slice_ref(s.bytes),
                    at: now,
                    times: 1,
                    state: State::OnTheWay,
                    delivered: self.delivered,
                    delivered_at: self.delivered_at,
                    first_sent_at: self.first_sent_at,
                    app_limited: self.app_limited(),
                };
                let len = self.sent[i].len();
                self.emitted += len;
                self.on_the_way += len;
                self.last_sent_at = now;
                if self.told.is_some() {
                    self.extra_budget += len as f64 * self.limits.extra_part;
                    self.due += self.share();
                    self.bare += 1;
                    self.later = 0;
                } else if self.easy {
                    self.extra_budget += len as f64 * EXTRA_PART;
                }
                self.history.push_back((now, s.sn));
                while self.history.len() > MOST_COVERED as usize {
                    self.history.pop_front();
                }
            }
            out.extend_from_slice(s.bytes);
        }
        if out.len() == HEADER_LEN {
            return None;
        }
        // Only confirmations: one that is lost makes the other end send its data again.
        let copy = if has_new {
            self.told_loss.is_none() && self.spare(out.len(), now)
        } else {
            self.lossy || self.loss_in >= 0.02
        };
        Some((out, copy))
    }

    /// One datagram of lost segments.
    fn send_again(&mut self, now: Instant) -> Option<BytesMut> {
        let mut out = BytesMut::with_capacity(DATAGRAM_LEN);
        while let Some(&sn) = self.lost.front() {
            let time = self.time_out(now);
            let app_limited = self.app_limited();
            let i = sn.wrapping_sub(self.first_sn) as usize;
            match self.sent.get_mut(i) {
                Some(s) if s.state == State::Lost => {
                    if out.is_empty() {
                        out.extend_from_slice(&self.header);
                        out[12] = FLAG_DATA | FLAG_ACK;
                    } else if out.len() + s.segment.len() > DATAGRAM_LEN {
                        break;
                    }
                    let at = out.len();
                    out.extend_from_slice(&s.segment);
                    out[at + 6..at + 8].copy_from_slice(&self.window_out);
                    out[at + 8..at + 12].copy_from_slice(&time);
                    out[at + 16..at + 20].copy_from_slice(&self.expected_out);
                    if self.on_the_way == 0 {
                        self.delivered_at = now;
                        self.first_sent_at = now;
                    }
                    s.state = State::OnTheWay;
                    s.at = now;
                    s.times += 1;
                    s.delivered = self.delivered;
                    s.delivered_at = self.delivered_at;
                    s.first_sent_at = self.first_sent_at;
                    s.app_limited = app_limited;
                    self.on_the_way += s.len();
                    self.last_sent_at = now;
                    self.counted_sent += 1;
                }
                _ => {}
            }
            self.lost.pop_front();
        }
        if out.is_empty() {
            return None;
        }
        self.spend(out.len(), now);
        Some(out)
    }

    fn mark_lost(&mut self, i: usize) {
        let s = &mut self.sent[i];
        s.state = State::Lost;
        self.on_the_way = self.on_the_way.saturating_sub(s.len());
        self.lost.push_back(self.first_sn.wrapping_add(i as u32));
        self.counted_lost += 1;
    }

    /// Looks at a datagram that came in.
    fn on_input(&mut self, datagram: &Bytes, now: Instant) {
        if datagram[13] & KNOWS_REPAIR != 0 && datagram[12] & (FLAG_RST | FLAG_PONG) == 0 {
            let told = (datagram[13] & !KNOWS_REPAIR).min(100) as f64 / 100.0;
            self.told_loss = Some(told);
            self.lossy = told >= 0.02;
        }
        if datagram[12] & FLAG_DATA == 0 {
            if datagram[12] & FLAG_ACK != 0 && self.srtt.is_none() {
                // The greeting may have been sent more than once, so this is only a first idea.
                self.srtt = self.hello_at.map(|t| now.saturating_duration_since(t));
                self.rttvar = self.srtt.unwrap_or_default() / 8;
            }
            return;
        }
        let before = self.delivered;
        for s in segments(datagram) {
            self.peer_free = u16::from_le_bytes([s.bytes[6], s.bytes[7]]) as u64;
            self.peer_free_max = self.peer_free_max.max(self.peer_free);
            self.peer_free_at = now;
            while self.first_sn != self.next_sn && (s.expected.wrapping_sub(self.first_sn) as i32) > 0 {
                self.arrived(0, now);
                self.sent.pop_front();
                self.first_sn = self.first_sn.wrapping_add(1);
            }
            if s.cmd == CMD_ACK {
                self.arrived(s.sn.wrapping_sub(self.first_sn) as usize, now);
            } else if s.cmd == CMD_PUSH {
                self.note_incoming(s.sn, datagram.slice_ref(&s.bytes[SEGMENT_HEADER_LEN..]), now);
            }
        }
        if self.delivered == before {
            return;
        }
        self.tail_probes = 0;
        if let Some(newest) = self.newest_arrived {
            let slack = self.slack();
            for i in 0..self.sent.len() {
                if self.sent[i].state == State::OnTheWay && self.sent[i].at + slack <= newest {
                    self.mark_lost(i);
                }
            }
        }
        self.count_losses(now);
    }

    fn tell(&self) -> u8 {
        KNOWS_REPAIR | (self.loss_in * 100.0).ceil().min(100.0) as u8
    }

    fn note_incoming(&mut self, sn: u32, data: Bytes, now: Instant) {
        let ahead = sn.wrapping_sub(self.next_in);
        self.news = true;
        if ahead >= 1024 {
            self.missing.retain(|m| m.0 != sn);
            let since = self.gaps.get(&sn).map(|since| now.saturating_duration_since(*since));
            if since.map_or(false, |since| since < self.rtt_min.map_or(REORDER, |rtt| rtt / 2)) {
                // It was not sent again within that time, so it was only overtaken by others.
                self.missed_in = self.missed_in.saturating_sub(1);
                self.came_in += 1;
            }
            self.filled(sn, now);
        } else {
            if ahead > 0 && self.told_loss.is_some() && self.short() {
                for sn in (0..ahead.min(ASK_FOR as u32)).map(|i| self.next_in.wrapping_add(i)) {
                    if !self.remembered.contains_key(&sn) {
                        self.missing.push_back((sn, now + ASK_AFTER, 0));
                    }
                }
            }
            self.expect(sn, now);
            self.came_in += 1;
            self.next_in = sn.wrapping_add(1);
            let all = self.missed_in + self.came_in;
            if all >= 100 || self.loss_in == 0.0 && self.missed_in >= 3 {
                let now_lost = self.missed_in as f64 / all as f64;
                self.loss_in = if self.loss_in == 0.0 { now_lost } else { self.loss_in * 0.7 + now_lost * 0.3 };
                self.missed_in = 0;
                self.came_in = 0;
            }
        }
        if self.told_loss.is_none() {
            // An end that knows no repair packets will not send any.
            return;
        }
        self.remembered.insert(sn, data);
        if self.remembered.len() > 2 * REMEMBERED as usize {
            let next = self.next_in;
            self.remembered.retain(|&sn, _| next.wrapping_sub(sn) as i32 <= REMEMBERED as i32);
        }
    }

    fn count_losses(&mut self, now: Instant) {
        let (sent, lost) = (self.counted_sent, self.counted_lost);
        let ratio = lost as f64 / sent.max(1) as f64;
        // The other end knows better, if it can tell.
        let told = self.told_loss.is_some();
        if !told && !self.lossy && lost >= 3 && ratio >= 0.02 {
            self.lossy = true;
        }
        if now.saturating_duration_since(self.counted_since) > Duration::from_secs(10) && sent >= 200 {
            self.loss = ratio;
            if !told {
                // Second copies hide most losses, so what is still seen is far less than the truth.
                self.lossy = ratio >= if self.lossy { 0.002 } else { 0.02 };
            }
            self.counted_since = now;
            self.counted_sent = 0;
            self.counted_lost = 0;
        }
    }

    fn arrived(&mut self, i: usize, now: Instant) {
        let Some(s) = self.sent.get_mut(i) else {
            return;
        };
        if s.state == State::Arrived || s.state == State::Unseen {
            return;
        }
        if s.state == State::OnTheWay {
            self.on_the_way = self.on_the_way.saturating_sub(s.len());
        }
        s.state = State::Arrived;
        let (at, times, app_limited) = (s.at, s.times, s.app_limited);
        let (delivered_then, then) = (s.delivered, s.delivered_at);
        let sending = at.saturating_duration_since(s.first_sent_at);
        self.delivered += s.len();
        self.delivered_at = now;
        let took = now.saturating_duration_since(at).max(Duration::from_millis(1));
        // Of a segment sent more than once, an early confirmation belongs to an earlier copy.
        let clear = times == 1 || self.rtt_min.map_or(false, |m| took >= m);
        if !clear {
            return;
        }
        self.newest_arrived = Some(self.newest_arrived.map_or(at, |n| n.max(at)));
        if times == 1 {
            self.note_round_trip(took, app_limited, now);
        }
        let new_round = delivered_then >= self.round_ends;
        if new_round {
            self.round += 1;
            self.round_ends = self.delivered;
        }
        self.first_sent_at = at;
        let rtt_min = self.rtt_min.unwrap_or(took);
        // Confirmations come in batches; the time it took to send is then the honest measure.
        let over = now.saturating_duration_since(then).max(sending).max(rtt_min).as_secs_f64();
        let rate = (self.delivered - delivered_then) as f64 / over;
        if !app_limited || rate >= self.rate() {
            while self.rates.back().map_or(false, |r| r.1 <= rate) {
                self.rates.pop_back();
            }
            self.rates.push_back((self.round, rate));
            while self.rates.front().map_or(false, |r| r.0 + 10 < self.round) {
                self.rates.pop_front();
            }
        }
        if new_round && !self.filled && !app_limited {
            if self.rate() >= self.full_rate * 1.25 {
                self.full_rate = self.rate();
                self.full_rounds = 0;
            } else {
                self.full_rounds += 1;
                self.filled = self.full_rounds >= 3;
            }
        }
        if now.saturating_duration_since(self.phase_at) >= rtt_min {
            self.phase_at = now;
            self.phase = (self.phase + 1) % 8;
        }
    }

    fn note_round_trip(&mut self, rtt: Duration, app_limited: bool, now: Instant) {
        if now.saturating_duration_since(self.lately.0) > LATELY {
            self.lately = (now, rtt, self.lately.1);
        } else {
            self.lately.1 = self.lately.1.min(rtt);
        }
        self.see_whether_easy(now);
        match (self.srtt, self.rtt_min) {
            (Some(srtt), Some(_)) => {
                let off = if rtt > srtt { rtt - srtt } else { srtt - rtt };
                self.rttvar = (self.rttvar * 3 + off) / 4;
                self.srtt = Some((srtt * 7 + rtt) / 8);
            }
            _ => {
                self.srtt = Some(rtt);
                self.rttvar = rtt / 8;
            }
        }
        if let Some((_, best)) = &mut self.rtt_probe {
            *best = Some(best.map_or(rtt, |b| b.min(rtt)));
        }
        if self.rtt_min.map_or(true, |m| rtt <= m) {
            self.rtt_min = Some(rtt);
            self.rtt_min_at = now;
        } else if self.rtt_min.map_or(false, |m| rtt <= m + RTT_NEAR) {
            // As short as that only if hardly anything waits on the line: nothing to find out, and
            // no need to hold back what is to be sent.
            self.rtt_min_at = now;
        } else if self.rtt_probe.is_none() && now.saturating_duration_since(self.rtt_min_at) > RTT_MIN_AGE {
            // Repair packets can fill a long line as well.
            let full = !self.short() && self.full_at.map_or(false, |at| at > self.rtt_min_at);
            if app_limited && !full {
                // The line is not full, so this is what the round trip is by now.
                self.rtt_min = Some(rtt);
                self.rtt_min_at = now;
            } else {
                let until = now + self.srtt.unwrap_or(rtt) + Duration::from_millis(200);
                self.rtt_probe = Some((until, None));
            }
        }
    }
}

/// Rebuilding lost packets: a Reed-Solomon code over bytes. Any `m` repair packets of a group
/// bring back any `m` of its segments.
mod repair {
    use std::sync::OnceLock;

    /// Repair packets for one group at most.
    pub const MOST: usize = 12;

    struct Tables {
        exp: [u8; 512],
        log: [u8; 256],
    }

    static TABLES: Tables = tables();

    const fn tables() -> Tables {
        let (mut exp, mut log) = ([0u8; 512], [0u8; 256]);
        let (mut i, mut x) = (0, 1u16);
        while i < 255 {
            exp[i] = x as u8;
            exp[i + 255] = x as u8;
            log[x as usize] = i as u8;
            x <<= 1;
            if x & 0x100 != 0 {
                x ^= 0x11d;
            }
            i += 1;
        }
        Tables { exp, log }
    }

    fn mul(a: u8, b: u8) -> u8 {
        if a == 0 || b == 0 {
            return 0;
        }
        TABLES.exp[TABLES.log[a as usize] as usize + TABLES.log[b as usize] as usize]
    }

    fn inv(a: u8) -> u8 {
        TABLES.exp[255 - TABLES.log[a as usize] as usize]
    }

    /// The factor of segment `i` in repair packet `which`: 1 / (x + y) with x and y from separate
    /// ranges, so that every square part of the matrix can be inverted.
    fn factor(which: u8, i: usize) -> u8 {
        inv((128 + which) ^ i as u8)
    }

    /// Every product there is: looking it up is the quickest way without special instructions.
    fn products() -> &'static [[u8; 256]] {
        static PRODUCTS: OnceLock<Vec<[u8; 256]>> = OnceLock::new();
        PRODUCTS.get_or_init(|| {
            (0..=255).map(|a| std::array::from_fn(|b| mul(a, b as u8))).collect()
        })
    }

    /// to += k * from, where `from` may be shorter.
    fn add(to: &mut [u8], from: &[u8], k: u8) {
        let times = &products()[k as usize];
        for (t, &f) in to.iter_mut().zip(from) {
            *t ^= times[f as usize];
        }
    }

    /// A segment takes part as its length (2 bytes) and its data, filled up with zeros.
    fn add_segment(to: &mut [u8], data: &[u8], k: u8) {
        add(to, &(data.len() as u16).to_le_bytes(), k);
        add(&mut to[2..], data, k);
    }

    /// Repair packets for `n` segments so that too many of all packets are rarely lost: once in a
    /// hundred groups, or in five hundred small ones, where more of them cost next to nothing. On a
    /// short line, which mostly has room, once in a thousand.
    pub fn how_many(n: usize, len: usize, loss: f64, short: bool) -> usize {
        let often_enough = match (short, n * len <= 1500) {
            (true, _) => 0.999,
            (false, true) => 0.998,
            (false, false) => 0.99,
        };
        // Losses come in bursts, so count on a little more than the average.
        let p = (loss * 1.2).clamp(0.0, 0.5);
        let most = MOST.min(n + 3);
        for r in 1..most {
            let all = n + r;
            let mut one = (1.0 - p).powi(all as i32);
            let mut fine = one;
            for lost in 1..=r {
                one *= (all - lost + 1) as f64 / lost as f64 * p / (1.0 - p);
                fine += one;
            }
            if fine >= often_enough {
                return r;
            }
        }
        most
    }

    pub fn encode(data: &[impl AsRef<[u8]>], which: u8, len: usize) -> Vec<u8> {
        let mut out = vec![0; len];
        for (i, d) in data.iter().enumerate() {
            add_segment(&mut out, d.as_ref(), factor(which, i));
        }
        out
    }

    /// The missing segments of a group, by their place in it. `None` when the packets do not fit
    /// together.
    pub fn decode(known: &[Option<&[u8]>], packets: &[(u8, &[u8])]) -> Option<Vec<(usize, Vec<u8>)>> {
        let missing: Vec<usize> = (0..known.len()).filter(|&i| known[i].is_none()).collect();
        let m = missing.len();
        if m == 0 {
            return Some(Vec::new());
        }
        let len = packets.first()?.1.len();
        let mut rows: Vec<(Vec<u8>, Vec<u8>)> = Vec::with_capacity(m);
        let mut used = Vec::with_capacity(m);
        for &(which, packet) in packets {
            if rows.len() == m {
                break;
            }
            if packet.len() != len || used.contains(&which) {
                continue;
            }
            used.push(which);
            let mut rest = packet.to_vec();
            for (i, data) in known.iter().enumerate() {
                if let Some(data) = data {
                    if data.len() + 2 > len {
                        return None;
                    }
                    add_segment(&mut rest, data, factor(which, i));
                }
            }
            rows.push((missing.iter().map(|&i| factor(which, i)).collect(), rest));
        }
        if rows.len() < m {
            return None;
        }
        for c in 0..m {
            let pivot = (c..m).find(|&r| rows[r].0[c] != 0)?;
            rows.swap(c, pivot);
            let k = inv(rows[c].0[c]);
            let (row, rest) = &mut rows[c];
            row.iter_mut().for_each(|x| *x = mul(*x, k));
            rest.iter_mut().for_each(|x| *x = mul(*x, k));
            for r in 0..m {
                if r != c && rows[r].0[c] != 0 {
                    let k = rows[r].0[c];
                    let (row, rest) = rows[c].clone();
                    add(&mut rows[r].0, &row, k);
                    add(&mut rows[r].1, &rest, k);
                }
            }
        }
        let mut found = Vec::with_capacity(m);
        for (i, (_, rest)) in missing.into_iter().zip(rows) {
            let n = u16::from_le_bytes([rest[0], rest[1]]) as usize;
            if n + 2 > len {
                return None;
            }
            found.push((i, rest[2..2 + n].to_vec()));
        }
        Some(found)
    }

    /// The factor of segment `sn` in repair packet `number` of those that cover a run of segments.
    /// Within 128 of each no two are alike.
    fn factor_of(number: u8, sn: u32) -> u8 {
        factor(number % 128, (sn % 128) as usize)
    }

    /// Repair packet `number` for the segments from `first` on.
    pub fn sum(number: u8, first: u32, data: &[impl AsRef<[u8]>], len: usize) -> Vec<u8> {
        let mut out = vec![0; len];
        for (d, sn) in data.iter().zip(0u32..) {
            add_segment(&mut out, d.as_ref(), factor_of(number, first.wrapping_add(sn)));
        }
        out
    }

    /// Works lost segments out of repair packets that each cover a run of segments: every one of
    /// them is an equation, and there have to be as many as there are unknown segments in them.
    #[derive(Default)]
    pub struct Puzzle {
        rows: Vec<Row>,
    }

    /// The sum of some unknown segments, each times its factor. The first one has the factor 1 and
    /// is in no other row.
    struct Row {
        unknown: Vec<(u32, u8)>,
        sum: Vec<u8>,
    }

    impl Row {
        fn factor(&self, sn: u32) -> Option<u8> {
            self.unknown.iter().find(|u| u.0 == sn).map(|u| u.1)
        }

        /// self += k * row
        fn add(&mut self, row: &Row, k: u8) {
            if self.sum.len() < row.sum.len() {
                self.sum.resize(row.sum.len(), 0);
            }
            add(&mut self.sum, &row.sum, k);
            for &(sn, f) in &row.unknown {
                let f = mul(f, k);
                match self.unknown.iter().position(|u| u.0 == sn) {
                    Some(i) if self.unknown[i].1 == f => {
                        self.unknown.remove(i);
                    }
                    Some(i) => self.unknown[i].1 ^= f,
                    None => self.unknown.push((sn, f)),
                }
            }
        }
    }

    impl Puzzle {
        const MOST: usize = 96;

        /// Takes in repair packet `number` for `known.len()` segments from `first` on. Returns
        /// those that are found out with it.
        pub fn add(
            &mut self,
            number: u8,
            first: u32,
            known: &[Option<impl AsRef<[u8]>>],
            packet: &[u8],
        ) -> Vec<(u32, Vec<u8>)> {
            let mut row = Row { unknown: Vec::new(), sum: packet.to_vec() };
            for (data, i) in known.iter().zip(0u32..) {
                let sn = first.wrapping_add(i);
                let k = factor_of(number, sn);
                match data {
                    Some(data) if data.as_ref().len() + 2 > packet.len() => return Vec::new(),
                    Some(data) => add_segment(&mut row.sum, data.as_ref(), k),
                    None => row.unknown.push((sn, k)),
                }
            }
            if self.rows.len() >= Self::MOST {
                self.rows.remove(0);
            }
            self.place(row);
            self.solved()
        }

        /// Segment `sn` has come in by itself.
        pub fn known(&mut self, sn: u32, data: &[u8]) -> Vec<(u32, Vec<u8>)> {
            if self.rows.iter().all(|r| r.factor(sn).is_none()) {
                return Vec::new();
            }
            let (with, without): (Vec<Row>, Vec<Row>) =
                self.rows.drain(..).partition(|r| r.factor(sn).is_some());
            self.rows = without;
            for mut row in with {
                let k = row.factor(sn).unwrap_or(0);
                if data.len() + 2 > row.sum.len() {
                    // Not made from this segment.
                    continue;
                }
                add_segment(&mut row.sum, data, k);
                row.unknown.retain(|u| u.0 != sn);
                self.place(row);
            }
            self.solved()
        }

        fn place(&mut self, mut row: Row) {
            for r in &self.rows {
                if let Some(k) = row.factor(r.unknown[0].0) {
                    row.add(r, k);
                }
            }
            let Some(&(sn, k)) = row.unknown.first() else {
                // It tells nothing new.
                return;
            };
            let k = inv(k);
            row.unknown.iter_mut().for_each(|u| u.1 = mul(u.1, k));
            let times = &products()[k as usize];
            row.sum.iter_mut().for_each(|x| *x = times[*x as usize]);
            for r in &mut self.rows {
                if let Some(k) = r.factor(sn) {
                    r.add(&row, k);
                }
            }
            self.rows.push(row);
        }

        fn solved(&mut self) -> Vec<(u32, Vec<u8>)> {
            let (done, rest): (Vec<Row>, Vec<Row>) =
                self.rows.drain(..).partition(|r| r.unknown.len() == 1);
            self.rows = rest;
            let mut found = Vec::with_capacity(done.len());
            for row in done {
                let n = u16::from_le_bytes([row.sum[0], row.sum[1]]) as usize;
                if n + 2 <= row.sum.len() {
                    found.push((row.unknown[0].0, row.sum[2..2 + n].to_vec()));
                }
            }
            found
        }
    }

    #[cfg(test)]
    mod tests {
        use super::*;

        /// Segments and repair packets as they would be sent, some of them lost: as soon as there
        /// are as many repair packets as segments are missing in them, everything is there.
        #[test]
        fn a_run_of_segments_is_rebuilt() {
            let mut x = 88172645463325252u64;
            let mut next = move || {
                x ^= x << 13;
                x ^= x >> 7;
                x ^= x << 17;
                (x >> 20) as usize
            };
            for round in 0..300 {
                let base = if round % 3 == 0 { u32::MAX - 40 } else { next() as u32 };
                let (cover, lost_of_100) = (1 + next() % 96, next() % 40);
                let data: Vec<Vec<u8>> =
                    (0..200).map(|_| (0..1 + next() % 90).map(|_| next() as u8).collect()).collect();
                let mut seen: Vec<Option<Vec<u8>>> = vec![None; data.len()];
                let (mut puzzle, mut number, mut equations) = (Puzzle::default(), 0u8, 0);
                let note = |found: Vec<(u32, Vec<u8>)>, seen: &mut Vec<Option<Vec<u8>>>| {
                    for (sn, d) in found {
                        let i = sn.wrapping_sub(base) as usize;
                        assert!(seen[i].is_none(), "found twice");
                        assert_eq!(d, data[i], "round {round} segment {i}");
                        seen[i] = Some(d);
                    }
                };
                for i in 0..data.len() {
                    // Now and then one that was missing is sent again.
                    let again = (next() % 30 == 0).then(|| next() % (i + 1));
                    let first = (next() % 100 >= lost_of_100).then_some(i);
                    for i in first.into_iter().chain(again) {
                        if seen[i].is_none() {
                            seen[i] = Some(data[i].clone());
                            note(puzzle.known(base.wrapping_add(i as u32), &data[i]), &mut seen);
                        }
                    }
                    if next() % 3 == 0 {
                        number = (number + 1) % 128;
                        let from = (i + 1).saturating_sub(cover);
                        let part = &data[from..=i];
                        let len = part.iter().map(|d| d.len()).max().unwrap() + 2;
                        let first = base.wrapping_add(from as u32);
                        let packet = sum(number, first, part, len);
                        if next() % 100 >= lost_of_100 && seen[from..=i].iter().any(|s| s.is_none()) {
                            equations += 1;
                            let found = puzzle.add(number, first, &seen[from..=i], &packet);
                            note(found, &mut seen);
                        }
                    }
                }
                // Enough repair packets for everything at the end bring back whatever they cover.
                let from = data.len() - cover;
                let first = base.wrapping_add(from as u32);
                for _ in 0..cover + 2 {
                    number = (number + 1) % 128;
                    let part = &data[from..];
                    let len = part.iter().map(|d| d.len()).max().unwrap() + 2;
                    if seen[from..].iter().any(|s| s.is_none()) {
                        let packet = sum(number, first, part, len);
                        note(puzzle.add(number, first, &seen[from..], &packet), &mut seen);
                    }
                }
                assert!(seen[from..].iter().all(|s| s.is_some()), "round {round}: {equations} equations");
            }
        }

        #[test]
        fn any_loss_up_to_the_number_of_repair_packets_is_rebuilt() {
            let mut x = 7u32;
            let mut next = move || {
                x ^= x << 13;
                x ^= x >> 17;
                x ^= x << 5;
                x
            };
            for n in 1..=12usize {
                let data: Vec<Vec<u8>> =
                    (0..n).map(|_| (0..1 + next() % 60).map(|_| next() as u8).collect()).collect();
                let len = data.iter().map(|d| d.len()).max().unwrap() + 2;
                let all: Vec<(u8, Vec<u8>)> =
                    (0..MOST as u8).map(|w| (w, encode(&data, w, len))).collect();
                for lost in 0u32..1 << n {
                    let m = lost.count_ones() as usize;
                    // Any m of the repair packets will do.
                    let first = next() as usize;
                    let packets: Vec<(u8, &[u8])> =
                        (0..m).map(|i| (first + i * 5) % MOST).map(|i| (all[i].0, &all[i].1[..])).collect();
                    let known: Vec<Option<&[u8]>> =
                        (0..n).map(|i| (lost >> i & 1 == 0).then(|| &data[i][..])).collect();
                    let found = decode(&known, &packets).unwrap();
                    assert_eq!(found.len(), m);
                    for (i, d) in found {
                        assert_eq!(d, data[i], "n {n} lost {lost:b}");
                    }
                }
            }
        }

        #[test]
        fn more_loss_means_more_repair_packets() {
            assert_eq!(how_many(1, 50, 0.02, false), 1);
            assert!(how_many(12, 1178, 0.18, false) > how_many(12, 1178, 0.05, false));
            assert!((1..=12).all(|n| how_many(n, 1178, 0.5, true) <= MOST));
            // A line that has lost nothing so far.
            assert_eq!([1, 4, 12].map(|n| how_many(n, 1178, 0.005, true)), [1, 1, 2]);
        }
    }
}

/// A segment as KCP would have received it, from its data and the front part of a repair packet.
fn kcp_segment(head: &[u8], sn: u32, data: &[u8]) -> BytesMut {
    let mut d = BytesMut::with_capacity(HEADER_LEN + SEGMENT_HEADER_LEN + data.len());
    d.extend_from_slice(&head[..HEADER_LEN]);
    d[12] = FLAG_DATA | FLAG_ACK;
    d.extend_from_slice(&head[..4]);
    d.extend_from_slice(&[CMD_PUSH, 0]);
    d.extend_from_slice(&head[20..22]);
    d.extend_from_slice(&head[22..26]);
    d.extend_from_slice(&sn.to_le_bytes());
    d.extend_from_slice(&head[26..30]);
    d.extend_from_slice(&(data.len() as u32).to_le_bytes());
    d.extend_from_slice(data);
    d
}

struct Segment<'a> {
    bytes: &'a [u8],
    cmd: u8,
    time: u32,
    sn: u32,
    /// The first number the sender of this segment still waits for.
    expected: u32,
}

fn segments(datagram: &[u8]) -> impl Iterator<Item = Segment<'_>> {
    let mut rest = datagram.get(HEADER_LEN..).unwrap_or(&[]);
    std::iter::from_fn(move || {
        let head = rest.get(..SEGMENT_HEADER_LEN)?;
        let word = |at: usize| u32::from_le_bytes([head[at], head[at + 1], head[at + 2], head[at + 3]]);
        let (cmd, time, sn, expected, len) = (head[4], word(8), word(12), word(16), word(20) as usize);
        let bytes = rest.get(..SEGMENT_HEADER_LEN.checked_add(len)?)?;
        rest = &rest[bytes.len()..];
        Some(Segment { bytes, cmd, time, sn, expected })
    })
}

/// Where the datagrams of one connection come from and go to.
pub enum Net {
    /// A socket of its own, connected to the other end.
    Own(Arc<UdpSocket>),
    /// The same, to a server that has not answered yet: a notice that nothing listens there is
    /// final.
    Server(Arc<UdpSocket>, AtomicBool),
    /// One socket for all connections of a server; the datagrams of this one arrive in `inbox`.
    Shared {
        socket: Arc<UdpSocket>,
        peer: SocketAddr,
        inbox: mpsc::Receiver<BytesMut>,
    },
}

impl Net {
    pub fn to_server(socket: UdpSocket) -> Self {
        Self::Server(Arc::new(socket), AtomicBool::new(false))
    }

    fn peer(&self) -> Option<SocketAddr> {
        match self {
            Net::Own(socket) | Net::Server(socket, _) => socket.peer_addr().ok(),
            Net::Shared { peer, .. } => Some(*peer),
        }
    }

    async fn send(&self, datagram: &[u8]) {
        let result = match self {
            Net::Own(socket) | Net::Server(socket, _) => socket.send(datagram).await,
            Net::Shared { socket, peer, .. } => socket.send_to(datagram, *peer).await,
        };
        if let Err(err) = result {
            self.failed(err).await;
        }
    }

    /// `None` when nothing can arrive any more.
    async fn recv(&mut self) -> Option<BytesMut> {
        let socket = match self {
            Net::Own(socket) | Net::Server(socket, _) => socket,
            Net::Shared { inbox, .. } => return inbox.recv().await,
        };
        let mut buf = BytesMut::zeroed(1500);
        match socket.recv(&mut buf).await {
            Ok(n) => buf.truncate(n),
            Err(err) => {
                buf.clear();
                self.failed(err).await;
            }
        }
        Some(buf)
    }

    /// An error is an unreachable notice from the network, routine while a direct connection
    /// forms: it counts as a lost packet. The pause keeps a broken socket from spinning.
    async fn failed(&self, err: io::Error) {
        if let Net::Server(_, refused) = self {
            if matches!(err.kind(), io::ErrorKind::ConnectionRefused | io::ErrorKind::ConnectionReset) {
                refused.store(true, Ordering::Relaxed);
            }
        }
        sleep(Duration::from_millis(5)).await;
    }

    fn refused(&self) -> bool {
        matches!(self, Net::Server(_, refused) if refused.load(Ordering::Relaxed))
    }
}

/// KCP must not limit or repeat much by itself: both are decided here.
pub fn kcp_config(conv: u32) -> KcpConfig {
    let mut config = KcpConfig::new_turbo(conv);
    config.nodelay = Some(0);
    config.resend = Some(0);
    config
}

/// Opens a connection over `net`, as the side that calls or as the one that is called. The stream
/// behaves like a TCP one: dropping it still delivers what was written, and reading fails once the
/// other end has closed or fallen silent.
pub async fn open(net: Net, limits: Limits, call: bool, within: Duration) -> ResultType<LinkStream> {
    let mut endpoint = KcpEndpoint::new();
    endpoint.set_kcp_config_factory(Box::new(kcp_config));
    endpoint.run().await;
    let output = endpoint.output_receiver().ok_or_else(|| anyhow!("no KCP output"))?;
    let link = Link::start(limits, net, endpoint.input_sender(), output);
    let greeted = async {
        if call {
            endpoint.connect(within, 0, 0, Bytes::new()).await
        } else {
            endpoint.accept().await
        }
    };
    let id = tokio::select! {
        id = timeout(within, greeted) => id??,
        _ = link.ended.notified() => bail!("nobody answers there"),
    };
    let kcp = KcpStream::new(&endpoint, id).ok_or_else(|| anyhow!("no KCP stream"))?;
    let stream = link.stream(kcp);
    tokio::spawn(keep(endpoint, id, link));
    Ok(stream)
}

/// Holds what a stream needs until it is done with.
async fn keep(endpoint: KcpEndpoint, id: ConnId, link: Link) {
    let mut let_go = None;
    let (mut told_at, mut told) = (Instant::now(), 0);
    loop {
        sleep(Duration::from_millis(500)).await;
        // Once a minute while there is something going on.
        if told_at.elapsed() >= REPORT_TO_LOG {
            let moved = link.moved();
            if moved > told + REPORT_TO_LOG.as_secs() * 1000 {
                log::info!("UDP with {}: {}", link.peer, link.describe());
            }
            (told_at, told) = (Instant::now(), moved);
        }
        match endpoint.peer_silent_for(&id) {
            Some(silent) if silent < SILENCE => {}
            Some(silent) => {
                log::info!("UDP with {}: no answer for {silent:?}, giving up", link.peer);
                break;
            }
            // Closed by both ends.
            None => break,
        }
        let (dead, closing) = {
            let c = link.lock();
            (c.dead, c.closing)
        };
        if dead || closing && let_go.get_or_insert_with(Instant::now).elapsed() >= LINGER {
            break;
        }
    }
    link.stop();
}

/// One connection's sending rules, shared by its stream and the task that moves its datagrams.
/// The task ends when `stop` is called or the KCP endpoint is gone.
#[derive(Clone)]
pub struct Link {
    control: Arc<Mutex<Control>>,
    changed: Arc<Notify>,
    ended: Arc<Notify>,
    writers: mpsc::Sender<WriteHalf<KcpStream>>,
    /// The other end, for the log.
    peer: Arc<str>,
}

impl Link {
    /// Starts moving datagrams between KCP and the network.
    pub fn start(
        limits: Limits,
        net: Net,
        input: mpsc::Sender<KcpPacket>,
        output: mpsc::Receiver<KcpPacket>,
    ) -> Self {
        let (writers, writer) = mpsc::channel(1);
        let peer = net.peer().map_or("?".to_owned(), |addr| addr.to_string());
        let link = Self {
            control: Arc::new(Mutex::new(Control::new(limits))),
            changed: Arc::new(Notify::new()),
            ended: Arc::new(Notify::new()),
            writers,
            peer: peer.into(),
        };
        tokio::spawn(link.clone().run(net, input, output, writer));
        link
    }

    fn lock(&self) -> MutexGuard<'_, Control> {
        self.control.lock().unwrap_or_else(|e| e.into_inner())
    }

    /// Ends the connection's work at once; what is still queued is dropped.
    pub fn stop(&self) {
        let writer = {
            let mut c = self.lock();
            c.dead = true;
            c.take_writer(Instant::now())
        };
        self.changed.notify_one();
        if let Some(w) = writer {
            w.wake();
        }
    }

    /// How many bytes were sent, and about how many came in.
    fn moved(&self) -> u64 {
        let c = self.lock();
        c.emitted + c.next_in as u64 * MSS
    }

    /// For the log: the line as seen from this end.
    pub fn describe(&self) -> String {
        let c = self.lock();
        let out = c.told.map(|t| t.loss).or(c.told_loss).unwrap_or(c.loss);
        // The server's status command reads this line up to "rebuilt".
        let mut line = format!(
            "round trip {} ms, up to {:.0} kB/s, lost on the way out {:.0} %, in {:.0} %, {} rebuilt",
            c.rtt_min.map_or(0, |r| r.as_millis()),
            c.rate() / 1024.0,
            out * 100.0,
            c.loss_in * 100.0,
            c.rebuilt
        );
        line += &format!(
            "; more exactly {:.2} %, {:.2} %; waited for lost ones: here {} times, up to {} ms",
            out * 100.0,
            c.loss_in * 100.0,
            c.waits,
            c.longest.as_millis()
        );
        match c.told {
            Some(told) => {
                line += &format!(", there {} times; {:.2} repair packets each", told.waits, c.share())
            }
            None => line += "; an older version there",
        }
        line
    }

    /// The byte stream the program reads and writes.
    pub fn stream(&self, kcp: KcpStream) -> LinkStream {
        let (reader, writer) = tokio::io::split(kcp);
        self.writers.try_send(writer).ok();
        self.changed.notify_one();
        LinkStream { link: self.clone(), reader }
    }

    async fn run(
        self,
        mut net: Net,
        input: mpsc::Sender<KcpPacket>,
        mut output: mpsc::Receiver<KcpPacket>,
        mut writers: mpsc::Receiver<WriteHalf<KcpStream>>,
    ) {
        let mut copies: VecDeque<(Instant, BytesMut)> = VecDeque::new();
        let mut writer: Option<WriteHalf<KcpStream>> = None;
        while !net.refused() {
            if writer.is_none() {
                writer = writers.try_recv().ok();
            }
            let now = Instant::now();
            while copies.front().map_or(false, |c| c.0 <= now) {
                if let Some((_, datagram)) = copies.pop_front() {
                    net.send(&datagram).await;
                }
            }
            // Before the connection stands there is nothing to hand over, only greetings to pass on.
            let (step, waker) = {
                let mut c = self.lock();
                let step = if writer.is_some() || c.finished || c.dead {
                    c.next_step(now)
                } else {
                    Step::Wait(None)
                };
                (step, c.take_writer(now))
            };
            if let Some(w) = waker {
                w.wake();
            }
            let (extras, tell, ask_at, extras_at) = {
                let mut c = self.lock();
                let mut extras = c.extras(now);
                extras.extend(c.ask(now));
                (extras, c.tell(), c.ask_at(), c.extras_at())
            };
            for mut datagram in extras {
                datagram[13] = tell;
                net.send(&datagram).await;
            }
            let mut wake_at = [copies.front().map(|c| c.0), ask_at, extras_at].into_iter().flatten().min();
            match step {
                Step::Hand(chunk) => {
                    if let Some(w) = writer.as_mut() {
                        if w.write_all(&chunk).await.is_err() {
                            break;
                        }
                    }
                    // Give KCP the chance to turn it into datagrams before going on.
                    if let Ok(packet) = output.try_recv() {
                        self.pass_on(packet, &net, &mut copies).await;
                    }
                    continue;
                }
                Step::Again(mut datagram, copy) => {
                    datagram[13] = self.lock().tell();
                    net.send(&datagram).await;
                    if copy {
                        copies.push_back((now + COPY_DELAY, datagram));
                    }
                    continue;
                }
                Step::Wait(at) => {
                    wake_at = match (wake_at, at) {
                        (Some(a), Some(b)) => Some(a.min(b)),
                        (a, b) => a.or(b),
                    };
                }
                Step::Finish => {
                    if self.lock().dead {
                        break;
                    }
                    // Everything is with KCP. Closing its writer sends the end mark once all of it
                    // is confirmed; until then this loop keeps repeating what is lost.
                    if let Some(mut w) = writer.take() {
                        w.shutdown().await.ok();
                    }
                    continue;
                }
            }
            tokio::select! {
                packet = output.recv() => {
                    let Some(packet) = packet else { break };
                    self.pass_on(packet, &net, &mut copies).await;
                }
                datagram = net.recv() => {
                    let Some(datagram) = datagram else { break };
                    if datagram.len() < HEADER_LEN {
                        continue;
                    }
                    if let Net::Server(socket, _) = &net {
                        // It answers, so from now on such a notice is a passing trouble.
                        net = Net::Own(socket.clone());
                    }
                    // The library keeps what it is given for itself, so it gets a copy.
                    let kept = Bytes::copy_from_slice(&datagram);
                    let rebuilt = {
                        let mut c = self.lock();
                        let now_in = Instant::now();
                        c.on_input(&kept, now_in);
                        if kept[12] == FLAG_REPAIR {
                            c.on_repair(kept.clone(), now_in)
                        } else {
                            c.solve(&kept, now_in)
                        }
                    };
                    let mut gone = kept[12] != FLAG_REPAIR && input.send(datagram.into()).await.is_err();
                    for datagram in rebuilt {
                        gone |= input.send(datagram.into()).await.is_err();
                    }
                    if gone {
                        break;
                    }
                }
                _ = sleep_until(wake_at.unwrap_or(now)), if wake_at.is_some() => {}
                _ = self.changed.notified() => {}
            }
        }
        self.stop();
        self.ended.notify_one();
        // Nothing to tell about an attempt that led to no connection.
        if self.lock().handed > 0 {
            log::info!("UDP with {} ended: {}", self.peer, self.describe());
        }
    }

    async fn pass_on(&self, packet: KcpPacket, net: &Net, copies: &mut VecDeque<(Instant, BytesMut)>) {
        let now = Instant::now();
        let (out, repairs, tell) = {
            let mut c = self.lock();
            (c.on_output(packet.inner(), now), c.repair_packets(now), c.tell())
        };
        if let Some((mut datagram, copy)) = out {
            datagram[13] = tell;
            net.send(&datagram).await;
            if copy {
                copies.push_back((now + COPY_DELAY, datagram));
            }
        }
        for mut datagram in repairs {
            datagram[13] = tell;
            net.send(&datagram).await;
        }
    }
}

pub struct LinkStream {
    link: Link,
    reader: ReadHalf<KcpStream>,
}

impl AsyncRead for LinkStream {
    fn poll_read(mut self: Pin<&mut Self>, cx: &mut Context<'_>, buf: &mut ReadBuf<'_>) -> Poll<io::Result<()>> {
        Pin::new(&mut self.reader).poll_read(cx, buf)
    }
}

impl AsyncWrite for LinkStream {
    fn poll_write(self: Pin<&mut Self>, cx: &mut Context<'_>, buf: &[u8]) -> Poll<io::Result<usize>> {
        let mut c = self.link.lock();
        if c.dead || c.closing {
            return Poll::Ready(Err(io::ErrorKind::BrokenPipe.into()));
        }
        if !c.may_accept(Instant::now()) {
            c.writer = Some(cx.waker().clone());
            return Poll::Pending;
        }
        c.queue.push_back(Bytes::copy_from_slice(buf));
        c.queued += buf.len() as u64;
        drop(c);
        self.link.changed.notify_one();
        Poll::Ready(Ok(buf.len()))
    }

    fn poll_flush(self: Pin<&mut Self>, _: &mut Context<'_>) -> Poll<io::Result<()>> {
        Poll::Ready(Ok(()))
    }

    fn poll_shutdown(self: Pin<&mut Self>, _: &mut Context<'_>) -> Poll<io::Result<()>> {
        self.link.lock().closing = true;
        self.link.changed.notify_one();
        Poll::Ready(Ok(()))
    }
}

impl Drop for LinkStream {
    fn drop(&mut self) {
        self.link.lock().closing = true;
        self.link.changed.notify_one();
    }
}
''',
    "src/zy_parts.rs": r'''//! ZyDesk: a long message goes in parts.
//!
//! What was seen (2027-01-02, 1.0.22, two sessions over a relay of 3 Mbit/s): after every
//! screenshot on the controlling computer both sessions stood still for ten seconds and more, and
//! then the decoder found more pictures waiting than it has room for. The screenshot was on the
//! clipboard, and the clipboard goes to every session at once, as one message: the picture as raw
//! pixels and as PNG, 3.2 MB for a screenshot of 1812 x 770. Both ends write a message to the
//! connection from the loop that also reads it, and wait there until it is written. So nothing
//! was read, no picture and no answer, until those megabytes had gone through the line, and the
//! keys and the mouse waited behind them. The other way round it is the same: a picture copied on
//! the controlled computer stands in front of the pictures of its screen.
//!
//! So a clipboard that is long is cut into parts. The loop sends one part at a time, as one of
//! the things it chooses between, and the other side answers each part; no more than `AHEAD`
//! parts are on their way unanswered. Whatever else is to be sent or read is never more than
//! those few parts behind, on any kind of connection. A newer clipboard takes the place of one
//! that is still on its way.
//!
//! And less is sent. The other side makes its own PNG from the raw pixels (Windows and Linux do),
//! so the PNG stays here. The raw pixels are packed after each row has been written as its
//! difference to the row above, where that is smaller: photographs and wallpapers pack to half of
//! what they did, text about the same. A window in which nobody has moved the mouse or pressed a
//! key for some minutes gets a long clipboard only when somebody does.
//!
//! Only between two programs that say they can (`zy_can`, sent with the login and its answer):
//! an older program gets what it always got, in the same way.

use base::message_proto::{
    message, misc, Clipboard, ClipboardFormat, Message, Misc, ZyPart, ZyPartAnswer,
};
use hbb_common::{
    compress::{compress, decompress},
    log,
    protobuf::Message as _,
};
use std::{
    sync::Arc,
    time::{Duration, Instant},
};

/// `zy_can`: long messages are taken in parts.
pub const PARTS: u32 = 1;
/// `zy_can`: pictures are taken with their rows as differences.
pub const ROWS: u32 = 2;
/// What this program can take.
pub const CAN: u32 = PARTS | ROWS;

/// The bytes of one part.
const PART: usize = 16 * 1024;
/// What is longer goes in parts. Up to here a message is written in one piece, in its place
/// between the others, as it always was: a third of a second on the slowest line.
const LONG: usize = 2 * PART;
/// Parts on their way without an answer. More of them only make the line busier for longer:
/// whatever else is sent meanwhile waits behind them, a tenth of a second for each at 160 kB/s.
const AHEAD: u32 = 2;
/// With a round trip of the session shorter than this (ms), one part at a time is enough: the
/// answer is back before the next one could have left anyway. Far away, the second part goes
/// while the answer to the first is still on its way.
const NEAR: u32 = 100;
/// The longest part that is taken.
const PART_MOST: usize = 4 * PART;
/// The longest message that is put together: what the pixels of a clipboard may unpack to.
const MOST: usize = 256 << 20;
/// A window without mouse or key for this long is not in use. Long enough that somebody who
/// goes to and fro between two windows finds in each what was copied in the other.
const UNUSED: Duration = Duration::from_secs(180);
/// Pictures smaller than this are left as they are.
const SMALL: usize = 4096;

/// What `Lane::incoming` makes of a message.
pub enum Incoming {
    /// Not for this module: to be handled as always.
    Pass(Message),
    /// A part was taken: this is to be sent back.
    Answer(Message),
    /// The last part was taken: this is to be sent back, and the whole message handled.
    Whole(Message, Message),
    /// Nothing to do.
    Nothing,
}

struct Out {
    id: u32,
    data: Vec<u8>,
    count: u32,
    /// The next part to send.
    next: u32,
    /// How many parts the other side has.
    answered: u32,
    since: Instant,
}

struct In {
    id: u32,
    count: u32,
    got: u32,
    data: Vec<u8>,
    since: Instant,
}

/// The long messages of one connection, both ways.
#[derive(Default)]
pub struct Lane {
    /// What the other side can take.
    can: u32,
    /// The other side makes its own PNG from raw pixels.
    light: bool,
    /// This is the controlling side: a window that is not in use waits.
    viewer: bool,
    out: Option<Out>,
    ids: u32,
    inn: Option<In>,
    /// When the mouse or a key was last sent.
    used: Option<Instant>,
    /// A long clipboard for a window that is not in use.
    kept: Option<Vec<u8>>,
    /// The round trip of the session in ms, as the controlled side measures it.
    round_trip: Option<u32>,
}

impl Lane {
    /// A connection has logged in. `can` is what the other side said with it.
    pub fn begin(&mut self, can: u32, platform: &str, viewer: bool, now: Instant) {
        *self = Lane {
            can,
            light: platform == "Windows" || platform == "Linux",
            viewer,
            used: Some(now),
            ids: self.ids,
            ..Default::default()
        };
        if can & PARTS != 0 {
            log::info!("parts: the other side takes a long clipboard in parts");
        }
    }

    /// A message of the controlling side on its way out. `None`: it is taken care of here.
    pub fn outgoing(&mut self, msg: Message, now: Instant) -> Option<Message> {
        match &msg.union {
            Some(message::Union::Clipboard(_)) | Some(message::Union::MultiClipboards(_)) => {
                self.clipboard_out(msg, now)
            }
            Some(message::Union::MouseEvent(_))
            | Some(message::Union::KeyEvent(_))
            | Some(message::Union::PointerDeviceEvent(_)) => {
                self.used = Some(now);
                if let Some(bytes) = self.kept.take() {
                    self.start(bytes, now);
                }
                Some(msg)
            }
            _ => Some(msg),
        }
    }

    /// A message of the controlled side on its way out, which other connections get too.
    pub fn outgoing_shared(&mut self, msg: Arc<Message>, now: Instant) -> Option<Arc<Message>> {
        match &msg.union {
            Some(message::Union::Clipboard(_)) | Some(message::Union::MultiClipboards(_)) => self
                .clipboard_out(Message::clone(&msg), now)
                .map(Arc::new),
            _ => Some(msg),
        }
    }

    fn clipboard_out(&mut self, mut msg: Message, now: Instant) -> Option<Message> {
        // Whatever is on its way or waiting is older than this.
        self.out = None;
        self.kept = None;
        adapt(&mut msg, self.can & ROWS != 0, self.light);
        if self.can & PARTS == 0 || msg.compute_size() as usize <= LONG {
            return Some(msg);
        }
        let Ok(bytes) = msg.write_to_bytes() else {
            return Some(msg);
        };
        let unused = self
            .used
            .map_or(true, |used| now.saturating_duration_since(used) > UNUSED);
        if self.viewer && unused {
            log::info!(
                "parts: a clipboard of {} kB waits until this window is used",
                bytes.len() / 1024
            );
            self.kept = Some(bytes);
        } else {
            self.start(bytes, now);
        }
        None
    }

    fn start(&mut self, data: Vec<u8>, now: Instant) {
        self.ids = self.ids.wrapping_add(1);
        let count = ((data.len() + PART - 1) / PART) as u32;
        log::info!(
            "parts: a clipboard of {} kB goes in {} parts",
            data.len() / 1024,
            count
        );
        self.out = Some(Out {
            id: self.ids,
            data,
            count,
            next: 0,
            answered: 0,
            since: now,
        });
    }

    /// The round trip of the session, where this side measures it itself.
    pub fn round_trip(&mut self, ms: u32) {
        if ms > 0 {
            self.round_trip = Some(ms);
        }
    }

    fn ahead(&self) -> u32 {
        match self.round_trip {
            Some(ms) if ms < NEAR => 1,
            _ => AHEAD,
        }
    }

    /// A long clipboard waits for its window to be used.
    pub fn keeps(&self) -> bool {
        self.kept.is_some()
    }

    /// The clipboard is not to go to the other side any more: what waits is dropped.
    pub fn forget(&mut self) {
        self.kept = None;
    }

    /// There is a part that may be sent now.
    pub fn has_part(&self) -> bool {
        self.out.as_ref().map_or(false, |out| {
            out.next < out.count && out.next - out.answered < self.ahead()
        })
    }

    /// The next part, as the message to send.
    pub fn part(&mut self) -> Option<Message> {
        if !self.has_part() {
            return None;
        }
        let out = self.out.as_mut()?;
        let from = out.next as usize * PART;
        let to = (from + PART).min(out.data.len());
        let part = ZyPart {
            id: out.id,
            index: out.next,
            count: out.count,
            data: out.data[from..to].to_vec().into(),
            ..Default::default()
        };
        out.next += 1;
        let mut misc = Misc::new();
        misc.set_zy_part(part);
        let mut msg = Message::new();
        msg.set_misc(misc);
        Some(msg)
    }

    fn answered(&mut self, id: u32, index: u32, now: Instant) {
        let Some(out) = self.out.as_mut() else {
            return;
        };
        if out.id != id || index >= out.next {
            return;
        }
        out.answered = out.answered.max(index + 1);
        if out.answered >= out.count {
            log::info!(
                "parts: the clipboard of {} kB is over there after {} ms",
                out.data.len() / 1024,
                now.saturating_duration_since(out.since).as_millis()
            );
            self.out = None;
        }
    }

    /// A message that has come in.
    pub fn incoming(&mut self, mut msg: Message, now: Instant) -> Incoming {
        match &mut msg.union {
            Some(message::Union::Misc(misc)) => match &mut misc.union {
                Some(misc::Union::ZyPart(part)) => {
                    let part = std::mem::take(part);
                    self.take(part, now)
                }
                Some(misc::Union::ZyPartAnswer(answer)) => {
                    let (id, index) = (answer.id, answer.index);
                    self.answered(id, index, now);
                    Incoming::Nothing
                }
                _ => Incoming::Pass(msg),
            },
            Some(message::Union::TestDelay(delay)) => {
                // The controlled side says every second what round trip it has measured.
                if self.viewer && !delay.from_client {
                    let ms = delay.last_delay;
                    self.round_trip(ms);
                }
                Incoming::Pass(msg)
            }
            Some(message::Union::Clipboard(_)) | Some(message::Union::MultiClipboards(_)) => {
                // A newer one that was short: what was being put together is out of date.
                self.inn = None;
                Incoming::Pass(msg)
            }
            _ => Incoming::Pass(msg),
        }
    }

    fn take(&mut self, part: ZyPart, now: Instant) -> Incoming {
        let fits = !part.data.is_empty() && part.data.len() <= PART_MOST;
        if part.index == 0 {
            // A new long message; one that was being put together is given up.
            self.inn = None;
            if !fits || part.count == 0 || part.count as usize > MOST / PART + 1 {
                return Incoming::Nothing;
            }
            self.inn = Some(In {
                id: part.id,
                count: part.count,
                got: 0,
                data: Vec::new(),
                since: now,
            });
        }
        // What does not follow on is left without an answer: the sender goes no further.
        let follows = self.inn.as_ref().map_or(false, |inn| {
            fits && part.id == inn.id
                && part.index == inn.got
                && part.count == inn.count
                && inn.data.len() + part.data.len() <= MOST
        });
        if !follows {
            if self.inn.take().is_some() {
                log::warn!("parts: a part does not follow on the ones before, the message is given up");
            }
            return Incoming::Nothing;
        }
        let Some(inn) = self.inn.as_mut() else {
            return Incoming::Nothing;
        };
        inn.data.extend_from_slice(&part.data);
        inn.got += 1;
        let mut misc = Misc::new();
        misc.set_zy_part_answer(ZyPartAnswer {
            id: part.id,
            index: part.index,
            ..Default::default()
        });
        let mut answer = Message::new();
        answer.set_misc(misc);
        if inn.got < inn.count {
            return Incoming::Answer(answer);
        }
        let Some(inn) = self.inn.take() else {
            return Incoming::Answer(answer);
        };
        // Nothing but a clipboard comes this way.
        match Message::parse_from_bytes(&inn.data) {
            Ok(whole)
                if matches!(
                    whole.union,
                    Some(message::Union::Clipboard(_)) | Some(message::Union::MultiClipboards(_))
                ) =>
            {
                log::info!(
                    "parts: a clipboard of {} kB has arrived in {} parts after {} ms",
                    inn.data.len() / 1024,
                    inn.count,
                    now.saturating_duration_since(inn.since).as_millis()
                );
                Incoming::Whole(answer, whole)
            }
            _ => {
                log::warn!("parts: what arrived in parts is not a clipboard, it is left out");
                Incoming::Answer(answer)
            }
        }
    }
}

/// Makes a clipboard what the other side takes best: one picture, not two, and its rows as
/// differences if the other side knows them (`rows`), as they were if it does not.
fn adapt(msg: &mut Message, rows: bool, light: bool) {
    let Some(message::Union::MultiClipboards(multi)) = &mut msg.union else {
        return;
    };
    let is = |c: &Clipboard, format: ClipboardFormat| c.format.enum_value() == Ok(format);
    let list = &mut multi.clipboards;
    if light && list.iter().any(|c| is(c, ClipboardFormat::ImageRgba)) {
        list.retain(|c| !is(c, ClipboardFormat::ImagePng));
    }
    list.retain_mut(|c| {
        if !is(c, ClipboardFormat::ImageRgba) {
            return true;
        }
        if rows && !c.zy_rows {
            rows_on(c);
            true
        } else if !rows && c.zy_rows {
            // One that this program got with its rows as differences and now passes on.
            rows_off(c)
        } else {
            true
        }
    });
}

fn pixels(c: &Clipboard) -> Option<Vec<u8>> {
    let raw = if c.compress {
        decompress(&c.content)
    } else {
        c.content.to_vec()
    };
    let width = usize::try_from(c.width).ok()?;
    let height = usize::try_from(c.height).ok()?;
    let len = width.checked_mul(height)?.checked_mul(4)?;
    (len > 0 && raw.len() == len).then_some(raw)
}

fn rows_on(c: &mut Clipboard) {
    if c.content.len() < SMALL {
        return;
    }
    let Some(mut raw) = pixels(c) else {
        return;
    };
    rows_up(&mut raw, c.width as usize);
    let packed = compress(&raw);
    // Worth it from a twentieth less.
    if !packed.is_empty() && packed.len() + c.content.len() / 20 < c.content.len() {
        c.content = packed.into();
        c.compress = true;
        c.zy_rows = true;
    }
}

/// `false`: the picture cannot be read, and is left out.
fn rows_off(c: &mut Clipboard) -> bool {
    let Some(mut raw) = pixels(c) else {
        return false;
    };
    rows_back(&mut raw, c.width as usize);
    let packed = compress(&raw);
    if !packed.is_empty() && packed.len() < raw.len() {
        c.content = packed.into();
        c.compress = true;
    } else {
        c.content = raw.into();
        c.compress = false;
    }
    c.zy_rows = false;
    true
}

/// Writes every row of a picture of `width` pixels (4 bytes each) as its difference to the row
/// above. What is not a whole number of rows is left as it is.
pub fn rows_up(data: &mut [u8], width: usize) {
    let row = width * 4;
    if row == 0 || data.len() % row != 0 {
        return;
    }
    let mut end = data.len();
    while end >= 2 * row {
        let (above, this) = data[end - 2 * row..end].split_at_mut(row);
        for (t, a) in this.iter_mut().zip(above.iter()) {
            *t = t.wrapping_sub(*a);
        }
        end -= row;
    }
}

/// The other way round.
pub fn rows_back(data: &mut [u8], width: usize) {
    let row = width * 4;
    if row == 0 || data.len() % row != 0 {
        return;
    }
    let mut start = row;
    while start + row <= data.len() {
        let (above, this) = data[start - row..start + row].split_at_mut(row);
        for (t, a) in this.iter_mut().zip(above.iter()) {
            *t = t.wrapping_add(*a);
        }
        start += row;
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use base::message_proto::{KeyEvent, MouseEvent, MultiClipboards, TestDelay};

    fn noise(len: usize, seed: u32) -> Vec<u8> {
        let mut x = seed.wrapping_mul(2654435761).wrapping_add(1);
        (0..len)
            .map(|_| {
                x ^= x << 13;
                x ^= x >> 17;
                x ^= x << 5;
                (x >> 8) as u8
            })
            .collect()
    }

    fn text(len: usize, seed: u32) -> Message {
        // not packed: the length is what the test says
        let mut msg = Message::new();
        msg.set_clipboard(Clipboard {
            content: noise(len, seed).into(),
            format: ClipboardFormat::Text.into(),
            ..Default::default()
        });
        msg
    }

    /// A picture like a photograph: it changes slowly from row to row, with some noise.
    fn photo(width: usize, height: usize) -> Vec<u8> {
        let grain = noise(width * height * 4, 7);
        let mut raw = Vec::with_capacity(width * height * 4);
        for y in 0..height {
            for x in 0..width {
                let i = (y * width + x) * 4;
                raw.push(((x * 3 + y * 2) / 7) as u8 ^ (grain[i] & 3));
                raw.push(((x + y * 5) / 9) as u8 ^ (grain[i + 1] & 3));
                raw.push(((x * 2 + y) / 5) as u8 ^ (grain[i + 2] & 3));
                raw.push(255);
            }
        }
        raw
    }

    fn rgba(raw: &[u8], width: usize) -> Clipboard {
        Clipboard {
            compress: true,
            content: compress(raw).into(),
            width: width as _,
            height: (raw.len() / width / 4) as _,
            format: ClipboardFormat::ImageRgba.into(),
            ..Default::default()
        }
    }

    fn png(len: usize) -> Clipboard {
        Clipboard {
            content: noise(len, 3).into(),
            format: ClipboardFormat::ImagePng.into(),
            ..Default::default()
        }
    }

    fn multi(list: Vec<Clipboard>) -> Message {
        let mut msg = Message::new();
        msg.set_multi_clipboards(MultiClipboards {
            clipboards: list,
            ..Default::default()
        });
        msg
    }

    fn formats(msg: &Message) -> Vec<ClipboardFormat> {
        match &msg.union {
            Some(message::Union::MultiClipboards(m)) => m
                .clipboards
                .iter()
                .map(|c| c.format.enum_value().unwrap())
                .collect(),
            _ => vec![],
        }
    }

    fn lane(can: u32, platform: &str, viewer: bool, now: Instant) -> Lane {
        let mut lane = Lane::default();
        lane.begin(can, platform, viewer, now);
        lane
    }

    fn mouse() -> Message {
        let mut msg = Message::new();
        msg.set_mouse_event(MouseEvent::new());
        msg
    }

    /// Carries everything from `a` to `b` and the answers back, as two loops would. Returns what
    /// arrived whole, and the most parts that were on their way at once.
    fn carry(a: &mut Lane, b: &mut Lane, now: Instant) -> (Vec<Message>, u32) {
        let mut whole = vec![];
        let mut most = 0;
        loop {
            let mut on_the_way = vec![];
            while let Some(part) = a.part() {
                on_the_way.push(part);
            }
            if on_the_way.is_empty() {
                break;
            }
            most = most.max(on_the_way.len() as u32);
            for part in on_the_way {
                match b.incoming(part, now) {
                    Incoming::Answer(answer) => assert!(matches!(a.incoming(answer, now), Incoming::Nothing)),
                    Incoming::Whole(answer, msg) => {
                        assert!(matches!(a.incoming(answer, now), Incoming::Nothing));
                        whole.push(msg);
                    }
                    Incoming::Nothing => {}
                    Incoming::Pass(_) => panic!("a part was passed on"),
                }
            }
        }
        (whole, most)
    }

    #[test]
    fn a_long_clipboard_arrives_as_it_was() {
        let now = Instant::now();
        for len in [LONG + 1, 3 * PART, 3 * PART + 1, 10 * PART - 7, 1_500_000] {
            let (mut a, mut b) = (lane(CAN, "Windows", false, now), lane(CAN, "Windows", true, now));
            let msg = text(len, len as u32);
            assert!(a.outgoing(msg.clone(), now).is_none(), "{len}");
            assert!(a.has_part());
            let (whole, most) = carry(&mut a, &mut b, now);
            assert_eq!(whole, vec![msg], "{len}");
            assert!(most <= AHEAD, "{len}: {most} on their way");
            assert!(!a.has_part() && a.out.is_none() && b.inn.is_none());
        }
    }

    #[test]
    fn what_is_short_goes_as_always() {
        let now = Instant::now();
        let mut a = lane(CAN, "Windows", true, now);
        let msg = text(LONG - 100, 1);
        assert_eq!(a.outgoing(msg.clone(), now), Some(msg));
        assert!(!a.has_part());
        // and so does everything for a program that does not say it takes parts
        let mut old = lane(0, "Windows", true, now);
        let msg = text(1_000_000, 2);
        assert_eq!(old.outgoing(msg.clone(), now), Some(msg));
        assert!(!old.has_part());
        // and what is no clipboard
        let mut msg = Message::new();
        msg.set_key_event(KeyEvent::new());
        assert_eq!(a.outgoing(msg.clone(), now), Some(msg));
    }

    #[test]
    fn no_more_than_two_parts_wait_for_their_answer() {
        let now = Instant::now();
        let mut a = lane(CAN, "Windows", false, now);
        a.outgoing(text(20 * PART, 1), now);
        let first = a.part().unwrap();
        let second = a.part().unwrap();
        assert!(!a.has_part() && a.part().is_none());
        let mut b = lane(CAN, "Windows", true, now);
        let Incoming::Answer(answer) = b.incoming(first, now) else { panic!() };
        a.incoming(answer, now);
        assert!(a.has_part());
        let third = a.part().unwrap();
        assert!(!a.has_part());
        // an answer for a part that was never sent, or of another message, changes nothing
        for (id, index) in [(a.ids, 7), (a.ids + 1, 1)] {
            let mut misc = Misc::new();
            misc.set_zy_part_answer(ZyPartAnswer { id, index, ..Default::default() });
            let mut msg = Message::new();
            msg.set_misc(misc);
            a.incoming(msg, now);
            assert!(!a.has_part());
        }
        drop((second, third));
    }

    #[test]
    fn near_by_one_part_at_a_time() {
        let now = Instant::now();
        let said = |ms: u32, from_client: bool| {
            let mut msg = Message::new();
            msg.set_test_delay(TestDelay { last_delay: ms, from_client, ..Default::default() });
            msg
        };
        // the controlling side hears the round trip from the other side
        let mut a = lane(CAN, "Windows", true, now);
        assert!(matches!(a.incoming(said(17, false), now), Incoming::Pass(_)));
        a.outgoing(text(20 * PART, 1), now);
        let first = a.part().unwrap();
        assert!(!a.has_part() && a.part().is_none());
        let mut b = lane(CAN, "Windows", false, now);
        let Incoming::Answer(answer) = b.incoming(first, now) else { panic!() };
        a.incoming(answer, now);
        assert!(a.part().is_some() && !a.has_part());
        // far away again: two
        a.incoming(said(210, false), now);
        assert!(a.part().is_some() && !a.has_part());
        // nothing measured yet (0), and what the controlling side itself sent and got back, say nothing
        a.incoming(said(0, false), now);
        a.incoming(said(5, true), now);
        assert_eq!(a.round_trip, Some(210));
        // the controlled side is told by its connection
        let mut host = lane(CAN, "Windows", false, now);
        host.incoming(said(17, false), now);
        assert_eq!(host.round_trip, None);
        host.round_trip(0);
        assert_eq!(host.round_trip, None);
        host.round_trip(16);
        host.outgoing_shared(Arc::new(text(20 * PART, 2)), now);
        assert!(host.part().is_some() && !host.has_part());
        // and it all arrives, one at a time
        let (mut a, mut b) = (lane(CAN, "Windows", false, now), lane(CAN, "Windows", true, now));
        a.round_trip(20);
        let msg = text(9 * PART + 5, 3);
        a.outgoing_shared(Arc::new(msg.clone()), now);
        let (whole, most) = carry(&mut a, &mut b, now);
        assert_eq!((whole, most), (vec![msg], 1));
    }

    #[test]
    fn a_newer_clipboard_takes_the_place_of_one_on_its_way() {
        let now = Instant::now();
        let (mut a, mut b) = (lane(CAN, "Windows", false, now), lane(CAN, "Windows", true, now));
        a.outgoing(text(10 * PART, 1), now);
        for _ in 0..2 {
            let part = a.part().unwrap();
            if let Incoming::Answer(answer) = b.incoming(part, now) {
                a.incoming(answer, now);
            }
        }
        assert!(b.inn.is_some());
        // a long one
        let newer = text(5 * PART, 2);
        a.outgoing(newer.clone(), now);
        let (whole, _) = carry(&mut a, &mut b, now);
        assert_eq!(whole, vec![newer]);
        // a short one: it goes as always, the parts stop, and the other side forgets its half
        a.outgoing(text(10 * PART, 3), now);
        let part = a.part().unwrap();
        b.incoming(part, now);
        let short = text(100, 4);
        assert_eq!(a.outgoing(short.clone(), now), Some(short.clone()));
        assert!(!a.has_part());
        assert!(matches!(b.incoming(short, now), Incoming::Pass(_)));
        assert!(b.inn.is_none());
    }

    #[test]
    fn parts_that_do_not_follow_on_are_not_answered() {
        let now = Instant::now();
        let mut a = lane(CAN, "Windows", false, now);
        a.outgoing(text(6 * PART, 1), now);
        let first = a.part().unwrap();
        let second = a.part().unwrap();
        // the second before the first
        let mut b = lane(CAN, "Windows", true, now);
        assert!(matches!(b.incoming(second.clone(), now), Incoming::Nothing));
        assert!(matches!(b.incoming(first.clone(), now), Incoming::Answer(_)));
        // the first again: it begins again
        assert!(matches!(b.incoming(first, now), Incoming::Answer(_)));
        assert!(matches!(b.incoming(second.clone(), now), Incoming::Answer(_)));
        // the same one twice
        assert!(matches!(b.incoming(second, now), Incoming::Nothing));
        assert!(b.inn.is_none());
        // parts that are empty, too long, or say nonsense about how many there are
        for (index, count, len) in [(0, 0, 10), (0, 3, 0), (0, 3, PART_MOST + 1), (0, u32::MAX, 10)] {
            let mut misc = Misc::new();
            misc.set_zy_part(ZyPart { id: 9, index, count, data: vec![1; len].into(), ..Default::default() });
            let mut msg = Message::new();
            msg.set_misc(misc);
            assert!(matches!(b.incoming(msg, now), Incoming::Nothing), "{index} {count} {len}");
            assert!(b.inn.is_none());
        }
    }

    #[test]
    fn only_a_clipboard_is_taken_in_parts() {
        let now = Instant::now();
        let mut b = lane(CAN, "Windows", false, now);
        let bytes = mouse().write_to_bytes().unwrap();
        let mut misc = Misc::new();
        misc.set_zy_part(ZyPart { id: 1, index: 0, count: 1, data: bytes.into(), ..Default::default() });
        let mut msg = Message::new();
        msg.set_misc(misc);
        assert!(matches!(b.incoming(msg, now), Incoming::Answer(_)));
        // and what is no message at all
        let mut misc = Misc::new();
        misc.set_zy_part(ZyPart { id: 2, index: 0, count: 1, data: vec![255; 40].into(), ..Default::default() });
        let mut msg = Message::new();
        msg.set_misc(misc);
        assert!(matches!(b.incoming(msg, now), Incoming::Answer(_)));
    }

    #[test]
    fn a_window_that_is_not_in_use_waits() {
        let start = Instant::now();
        let mut a = lane(CAN, "Windows", true, start);
        let mut b = lane(CAN, "Windows", false, start);
        // in use: at once
        let msg = text(4 * PART, 1);
        assert!(a.outgoing(msg.clone(), start + UNUSED).is_none());
        assert!(a.has_part());
        assert_eq!(carry(&mut a, &mut b, start).0, vec![msg]);
        // nobody has touched it for a while: it waits
        let later = start + UNUSED + Duration::from_secs(1);
        let msg = text(4 * PART, 2);
        assert!(a.outgoing(msg.clone(), later).is_none());
        assert!(!a.has_part() && a.keeps());
        // what is short does not wait, and the long one before it is out of date
        let short = text(50, 3);
        assert_eq!(a.outgoing(short.clone(), later), Some(short));
        assert!(a.kept.is_none());
        // the mouse: the one that waited goes, after the mouse
        let msg = text(4 * PART, 4);
        a.outgoing(msg.clone(), later);
        assert!(!a.has_part());
        assert_eq!(a.outgoing(mouse(), later + Duration::from_secs(5)), Some(mouse()));
        assert!(a.has_part() && a.kept.is_none());
        assert_eq!(carry(&mut a, &mut b, later).0, vec![msg]);
        // the clipboard was switched off for this window meanwhile: what waited does not go
        let much_later = later + UNUSED + Duration::from_secs(10);
        a.outgoing(text(4 * PART, 6), much_later);
        assert!(a.keeps());
        a.forget();
        assert_eq!(a.outgoing(mouse(), much_later), Some(mouse()));
        assert!(!a.keeps() && !a.has_part());
        // the controlled side never waits
        let mut host = lane(CAN, "Windows", false, start);
        assert!(host.outgoing_shared(Arc::new(text(4 * PART, 5)), later).is_none());
        assert!(host.has_part());
        // and what is no clipboard is handed back as it came
        let other = Arc::new(mouse());
        assert!(Arc::ptr_eq(&host.outgoing_shared(other.clone(), later).unwrap(), &other));
    }

    #[test]
    fn the_rows_come_back_as_they_were() {
        for (width, height) in [(1, 1), (1, 5), (7, 1), (3, 2), (64, 33), (1812, 40)] {
            let raw = noise(width * height * 4, (width * 31 + height) as u32);
            let mut data = raw.clone();
            rows_up(&mut data, width);
            if height > 1 {
                assert_ne!(data, raw, "{width} x {height}");
            }
            assert_eq!(data[..width * 4], raw[..width * 4]);
            rows_back(&mut data, width);
            assert_eq!(data, raw, "{width} x {height}");
        }
        // what is no whole number of rows is left alone
        let raw = noise(50, 1);
        let mut data = raw.clone();
        rows_up(&mut data, 4);
        rows_back(&mut data, 0);
        assert_eq!(data, raw);
    }

    #[test]
    fn one_picture_and_smaller() {
        let (width, height) = (640, 360);
        let raw = photo(width, height);
        let before = multi(vec![text(10, 1).clipboard().clone(), rgba(&raw, width), png(50_000)]);
        let size = |msg: &Message| msg.compute_size() as usize;

        // a program that knows the rows
        let mut msg = before.clone();
        adapt(&mut msg, true, true);
        assert_eq!(formats(&msg), vec![ClipboardFormat::Text, ClipboardFormat::ImageRgba]);
        let Some(message::Union::MultiClipboards(m)) = &msg.union else { panic!() };
        let picture = &m.clipboards[1];
        assert!(picture.zy_rows && picture.compress);
        assert!(size(&msg) * 3 < size(&before) * 2, "{} of {}", size(&msg), size(&before));
        // what the other side does with it
        let mut back = decompress(&picture.content);
        rows_back(&mut back, width);
        assert_eq!(back, raw);

        // passed on to a program that does not know them: as it was, without the PNG
        let mut old = msg.clone();
        adapt(&mut old, false, true);
        let Some(message::Union::MultiClipboards(m)) = &old.union else { panic!() };
        assert!(!m.clipboards[1].zy_rows);
        assert_eq!(decompress(&m.clipboards[1].content), raw);

        // an older program on Windows: the picture it always got, without the PNG
        let mut msg = before.clone();
        adapt(&mut msg, false, true);
        assert_eq!(formats(&msg), vec![ClipboardFormat::Text, ClipboardFormat::ImageRgba]);
        let Some(message::Union::MultiClipboards(m)) = &msg.union else { panic!() };
        assert_eq!(m.clipboards[1], rgba(&raw, width));

        // a computer that makes no PNG of its own keeps both
        let mut msg = before.clone();
        adapt(&mut msg, false, false);
        assert_eq!(msg, before);

        // a PNG alone stays
        let alone = multi(vec![png(50_000)]);
        let mut msg = alone.clone();
        adapt(&mut msg, true, true);
        assert_eq!(msg, alone);

        // text packs no better with its rows as differences: it stays as it was
        let lines: Vec<u8> = (0..width * height * 4).map(|i| if (i / (width * 4)) % 9 == 0 { 0 } else { 255 }).collect();
        let mut msg = multi(vec![rgba(&lines, width)]);
        let plain = msg.clone();
        adapt(&mut msg, true, true);
        assert!(size(&msg) <= size(&plain));

        // a picture that cannot be read is left out when it would have to be turned back
        let mut broken = rgba(&raw, width);
        broken.zy_rows = true;
        broken.height += 1;
        let mut msg = multi(vec![text(10, 1).clipboard().clone(), broken]);
        adapt(&mut msg, false, true);
        assert_eq!(formats(&msg), vec![ClipboardFormat::Text]);
    }

    #[test]
    fn a_screenshot_goes_over_whole() {
        let now = Instant::now();
        let (width, height) = (1280, 720);
        let raw = photo(width, height);
        let msg = multi(vec![rgba(&raw, width), png(300_000)]);
        let (mut a, mut b) = (lane(CAN, "Windows", true, now), lane(CAN, "Windows", false, now));
        assert!(a.outgoing(msg, now).is_none());
        let (whole, most) = carry(&mut a, &mut b, now);
        assert!(most <= AHEAD);
        assert_eq!(formats(&whole[0]), vec![ClipboardFormat::ImageRgba]);
        let Some(message::Union::MultiClipboards(m)) = &whole[0].union else { panic!() };
        let mut back = decompress(&m.clipboards[0].content);
        assert!(m.clipboards[0].zy_rows);
        rows_back(&mut back, width);
        assert_eq!(back, raw);
    }
}
''',
    "src/zy_punch.rs": r'''//! ZyDesk: finds the way between two computers that both sit behind a router, over UDP.
//!
//! Each side knows the address and port the server has seen for the other one, and sends to it until
//! something comes back. That is all it takes where both routers keep the outside port of a socket.
//! Many routers of companies do not: every destination gets a port of its own, so what the server
//! has seen is not what the other computer is going to see. Such a router hands its ports out in a
//! row, though. One that was measured takes them in turn from a low end going up and from a high
//! end going down, and the connections of everybody else behind it use up a hundred or more of
//! each every second. So
//!  - the side behind such a router opens a few dozen sockets, some at once and then one every
//!    25 ms. Each of them gets the port the router has arrived at by then, on one end or the other,
//!  - the side whose router keeps its port sends to the ports around the one the server has seen,
//!    on both sides of it and the nearest first, further and further away as time passes: what
//!    the server has seen is the older the further away the other computer is. Its own router then
//!    lets in whatever comes back from one of these ports, and the socket of the other side that
//!    got such a port is through. Which of the two packets is first does not matter; as soon as
//!    one of them has come in, no more ports are tried. After three
//!    searches in a row that found no way to an address, only a few ports are tried there: to a
//!    router that picks its ports at random this would be knocking on doors for nothing,
//!  - whatever comes from the other computer's address counts, whichever port it comes from, and is
//!    answered to that port,
//!  - and the router on the side that keeps its port is asked to let the connection in
//!    (zy_router.rs).
//! Whoever gets through this way still has to prove who he is, just as over the relay.

use crate::zy_router;
use hbb_common::{
    bail,
    bytes::BytesMut,
    futures::future::select_all,
    log,
    protobuf::Message as _,
    rand,
    rendezvous_proto::{rendezvous_message, RendezvousMessage, TestNatRequest},
    config::Config,
    socket_client::{new_direct_udp_for, new_direct_udp_for_unverified},
    tokio::{
        self,
        net::UdpSocket,
        time::{sleep, sleep_until, timeout, Duration, Instant},
    },
    ResultType,
};
use std::{
    collections::HashMap,
    io::ErrorKind,
    net::{IpAddr, SocketAddr},
    sync::{
        atomic::{AtomicU32, Ordering},
        Arc, Mutex,
    },
};

/// The two kinds of packets, the same as punch_udp in common.rs uses: a question with a number
/// nobody else knows, and the answer with that number.
const QUESTION: [u8; 4] = *b"RDP?";
const ANSWER: [u8; 4] = *b"RDP!";
/// Both sides start within one round trip of each other; what has not worked by then never will.
pub const TIME: Duration = Duration::from_secs(3);
const FIRST_PAUSE: Duration = Duration::from_millis(20);
const LONGEST_PAUSE: Duration = Duration::from_millis(200);
/// Where both routers seem to keep their ports, help is only needed if that turns out to be wrong.
const HELP_AFTER: Duration = Duration::from_millis(600);
/// The port the server has seen gets this much time before the ones around it are tried, where
/// the other router is not known to move.
const AROUND_AFTER: Duration = Duration::from_millis(120);
/// How far from the port the server has seen the ports are tried. A busy router moves on by some
/// 250 ports a second. Between the server seeing the port and the other side opening its sockets
/// two round trips of this side to the server pass: next to nothing in one country, half a second
/// to another continent. (A request that is sent again tells a port that was seen just then.)
/// The nearest ones are tried twice, because a single packet can get lost.
const AROUND: u16 = 128;
const AROUND_FAR: u16 = 384;
/// The same where it is only not certain that the other router keeps its port.
const AROUND_UNSURE: u16 = 64;
/// And where the last searches found no way to that address: once, and no further than this.
const AROUND_IN_VAIN: u16 = 32;
const IN_VAIN: u8 = 3;
/// Ports tried in a second. The count goes by the clock, because Windows does not wake a program
/// up every millisecond.
const PORTS_A_SECOND: f64 = 1000.0;
const AROUND_PAUSE: Duration = Duration::from_millis(2);
/// The sockets of the side whose router moves: so many at once, then one more at a time.
const SOCKETS_AT_ONCE: usize = 6;
const SOCKET_EVERY: Duration = Duration::from_millis(25);
const MOST_SOCKETS: usize = 40;
/// A router keeps a connection that stands even after the port is closed again.
const CLOSE_AFTER: Duration = Duration::from_secs(15);
/// The other side of one connection is answered on this many ports at most.
const MOST_PORTS: usize = 8;

/// How many times a direct way was looked for from this program.
static CALLS: AtomicU32 = AtomicU32::new(0);

/// How many searches in a row, with ports around the seen one tried, found no way to an address.
static IN_VAIN_AT: Mutex<Option<HashMap<IpAddr, u8>>> = Mutex::new(None);

fn in_vain(ip: IpAddr) -> u8 {
    let known = IN_VAIN_AT.lock().unwrap_or_else(|e| e.into_inner());
    known.as_ref().and_then(|k| k.get(&ip).copied()).unwrap_or(0)
}

fn note_outcome(ip: IpAddr, found: bool) {
    let mut known = IN_VAIN_AT.lock().unwrap_or_else(|e| e.into_inner());
    let known = known.get_or_insert_with(HashMap::new);
    if found {
        known.remove(&ip);
    } else {
        if known.len() >= 256 {
            known.clear();
        }
        let n = known.entry(ip).or_insert(0);
        *n = n.saturating_add(1);
    }
}

pub fn calls() -> u32 {
    CALLS.load(Ordering::Relaxed)
}

/// Which of the two routers gives every destination a port of its own, as far as is known.
#[derive(Clone, Copy, Debug, Default)]
pub struct Moves {
    pub ours: bool,
    pub theirs: bool,
}

/// How long a relay that is ready waits for a direct connection that is still being tried.
/// `failures`: how many times in a row there was none with this computer.
pub fn patience(failures: i32) -> u64 {
    if failures < 3 {
        1800
    } else {
        700
    }
}

/// The controlling side: returns once the other computer has answered, with the socket it
/// answered on. That socket is connected to it. `server` is the one that brings the two
/// computers together; it is only asked which ports the router is handing out, for the log.
pub async fn call(
    socket: Arc<UdpSocket>,
    peer: SocketAddr,
    moves: Moves,
    server: &str,
) -> ResultType<Arc<UdpSocket>> {
    CALLS.fetch_add(1, Ordering::Relaxed);
    if moves.ours && !server.is_empty() {
        tokio::spawn(watch_ports(server.to_owned()));
    }
    meet(socket, peer, moves, false).await.map(|m| m.0)
}

/// The controlled side: returns the socket the other computer came in on, connected to it, and
/// the first packet of the connection.
pub async fn listen(
    socket: Arc<UdpSocket>,
    peer: SocketAddr,
    moves: Moves,
) -> ResultType<(Arc<UdpSocket>, Option<BytesMut>)> {
    meet(socket, peer, moves, true).await
}

fn packet(kind: &[u8; 4], number: u64) -> [u8; 12] {
    let mut p = [0u8; 12];
    p[..4].copy_from_slice(kind);
    p[4..].copy_from_slice(&number.to_le_bytes());
    p
}

fn number(p: &[u8], kind: &[u8; 4]) -> Option<u64> {
    if p.len() != 12 || p[..4] != kind[..] {
        return None;
    }
    p[4..].try_into().ok().map(u64::from_le_bytes)
}

/// How many ports are tried in all: those up to `far` away on either side, and those up to `near`
/// away a second time.
fn ports_around(near: u16, far: u16) -> u32 {
    2 * (far as u32 + near as u32)
}

/// The `n`-th port to try around `seen`: one above, one below, two above, two below and so on up
/// to `far` away, and then the same again from the start. None where there is no such port.
fn port_around(seen: u16, far: u16, n: u32) -> Option<u16> {
    let n = if n < 2 * far as u32 { n } else { n - 2 * far as u32 };
    let away = (n / 2 + 1) as i32;
    let port = seen as i32 + if n % 2 == 0 { away } else { -away };
    (1024..=65535).contains(&port).then_some(port as u16)
}

/// Waits until one of the sockets has something to read, and says which.
async fn any(sockets: &[Arc<UdpSocket>]) -> usize {
    select_all(sockets.iter().map(|s| Box::pin(s.readable()))).await.1
}

/// What is written down when the search ends without a way, also when the relay was taken
/// meanwhile and nobody waits for the outcome any more.
struct Search {
    began: Instant,
    peer: IpAddr,
    found: bool,
    over: bool,
    asked: u32,
    sockets: usize,
    heard: u32,
    errors: u32,
    tried: u32,
    open: bool,
    moves: Moves,
}

impl Search {
    fn outcome(&self) -> String {
        format!(
            "{} questions from {} socket(s), {} from the other side, {} errors, {} ports tried around the one the server saw, router {}, {:?}",
            self.asked,
            self.sockets,
            self.heard,
            self.errors,
            self.tried,
            if self.open { "open" } else { "not open" },
            self.moves
        )
    }
}

impl Drop for Search {
    fn drop(&mut self) {
        if self.tried > 0 {
            note_outcome(self.peer, self.found);
        }
        if !self.found && !self.over {
            log::info!(
                "direct way over UDP: stopped after {:?}, another way to connect was ready first: {}",
                self.began.elapsed(),
                self.outcome()
            );
        }
    }
}

async fn meet(
    first: Arc<UdpSocket>,
    peer: SocketAddr,
    moves: Moves,
    listen: bool,
) -> ResultType<(Arc<UdpSocket>, Option<BytesMut>)> {
    let ours: u64 = rand::random();
    let question = packet(&QUESTION, ours);
    let mut data = [0u8; 1500];
    // The server's answers to the port test may still be waiting.
    while first.try_recv_from(&mut data).is_ok() {}

    let began = Instant::now();
    let until = began + TIME;
    let port = first.local_addr()?.port();
    let mut sockets = vec![first];
    let mut to = vec![peer];
    let mut pause = FIRST_PAUSE;
    let mut next = began;
    let mut search = Search {
        began,
        peer: peer.ip(),
        found: false,
        over: false,
        asked: 0,
        sockets: 1,
        heard: 0,
        errors: 0,
        tried: 0,
        open: false,
        moves,
    };

    // More sockets help where our router moves and theirs does not: theirs then lets in what
    // comes from the ports around the one the server has seen.
    let mut next_socket = (moves.ours && !moves.theirs).then_some(began);
    // Help is of use on the side whose router keeps the port, because there the other side knows
    // where to send to. The same side tries the ports around the one the server has seen.
    let help = if moves.ours {
        None
    } else {
        Some(began + if moves.theirs { Duration::ZERO } else { HELP_AFTER })
    };
    let (near, far) = if in_vain(peer.ip()) >= IN_VAIN {
        (0, AROUND_IN_VAIN)
    } else if moves.theirs {
        (AROUND, AROUND_FAR)
    } else {
        (AROUND_UNSURE, AROUND_UNSURE)
    };
    let ports = ports_around(near, far);
    let around_from = help.map(|t| if moves.theirs { t } else { t + AROUND_AFTER });
    let mut next_around = around_from;
    let door = async {
        match help {
            Some(t) => {
                sleep_until(t).await;
                zy_router::open(peer, port).await
            }
            None => None,
        }
    };
    tokio::pin!(door);
    let mut waiting_for_door = true;
    let mut open = None;

    let (winner, from, first_packet) = 'search: loop {
        tokio::select! {
            _ = sleep_until(until) => {
                search.over = true;
                let outcome = search.outcome();
                log::info!("direct way over UDP not found: {outcome}");
                bail!("no direct way over UDP: {outcome}");
            }
            _ = sleep_until(next) => {
                for s in &sockets {
                    for a in &to {
                        s.send_to(&question, *a).await.ok();
                    }
                }
                search.asked += 1;
                next = Instant::now() + pause;
                pause = LONGEST_PAUSE.min(pause.mul_f32(1.5));
            }
            _ = sleep_until(next_socket.unwrap_or(until)), if next_socket.is_some() => {
                let now = Instant::now();
                let due = 1 + SOCKETS_AT_ONCE
                    + (now.saturating_duration_since(began).as_millis() / SOCKET_EVERY.as_millis()) as usize;
                next_socket = Some(now + SOCKET_EVERY);
                while sockets.len() < due.min(MOST_SOCKETS) {
                    let more = crate::zy_relay::roomy(sockets[0].clone()).await;
                    if Arc::ptr_eq(&more, &sockets[0]) {
                        // No further socket to be had.
                        next_socket = None;
                        break;
                    }
                    for a in &to {
                        more.send_to(&question, *a).await.ok();
                    }
                    sockets.push(more);
                }
                search.sockets = sockets.len();
                if sockets.len() >= MOST_SOCKETS {
                    next_socket = None;
                }
            }
            _ = sleep_until(next_around.unwrap_or(until)), if next_around.is_some() => {
                let since = Instant::now().saturating_duration_since(around_from.unwrap_or(began));
                let due = ((since.as_secs_f64() * PORTS_A_SECOND) as u32 + 1).min(ports);
                while search.tried < due {
                    if let Some(port) = port_around(peer.port(), far, search.tried) {
                        sockets[0].send_to(&question, SocketAddr::new(peer.ip(), port)).await.ok();
                    }
                    search.tried += 1;
                }
                next_around = (search.tried < ports).then(|| Instant::now() + AROUND_PAUSE);
            }
            opened = &mut door, if waiting_for_door => {
                waiting_for_door = false;
                search.open = opened.is_some();
                open = opened;
            }
            i = any(&sockets) => loop {
                match sockets[i].try_recv_from(&mut data) {
                    Err(e) if e.kind() == ErrorKind::WouldBlock => break,
                    Err(_) => {
                        // "Nobody listens on that port" is to be expected here, and Windows reports
                        // it for every single packet that was sent to one.
                        search.errors += 1;
                        if search.errors > 200 {
                            sleep(Duration::from_millis(10)).await;
                        }
                        break;
                    }
                    // Another computer, or the server once more.
                    Ok((_, from)) if from.ip() != peer.ip() => {}
                    Ok((n, from)) => {
                        let p = &data[..n];
                        if number(p, &ANSWER) == Some(ours) {
                            if !listen {
                                break 'search (i, from, None);
                            }
                        } else if let Some(theirs) = number(p, &QUESTION) {
                            search.heard += 1;
                            // What came in from there goes out to there: no need to try further.
                            next_around = None;
                            sockets[i].send_to(&packet(&ANSWER, theirs), from).await.ok();
                            if !to.contains(&from) && to.len() < MOST_PORTS {
                                to.push(from);
                                sockets[i].send_to(&question, from).await.ok();
                            }
                        } else if n > 12 && listen {
                            break 'search (i, from, Some(BytesMut::from(p)));
                        }
                    }
                }
            },
        }
    };
    search.found = true;
    let n = sockets.len();
    let socket = sockets.swap_remove(winner);
    drop(sockets);
    socket.connect(from).await?;
    let away = from.port() as i32 - peer.port() as i32;
    log::info!(
        "direct way over UDP found in {:?}{}{}{}",
        began.elapsed(),
        if n > 1 { format!(", on socket {} of {n}", winner + 1) } else { String::new() },
        if from == peer {
            String::new()
        } else if search.tried > 0 {
            format!(", from another port ({away:+} from the one the server saw, {} tried)", search.tried)
        } else {
            format!(", from another port ({away:+} from the one the server saw)")
        },
        if open.is_some() { ", router open" } else { "" }
    );
    if let Some(open) = open {
        tokio::spawn(async move {
            sleep(CLOSE_AFTER).await;
            drop(open);
        });
    }
    Ok((socket, first_packet))
}

/// The controlled side's socket for the direct connection, and the address of the server that
/// its answer goes to. The server sees the socket's outside port from that answer.
///
/// Where the server's name stands for several addresses, a TCP connection shows which of them can
/// be reached (new_direct_udp_for). With a single address there is nothing to choose between, and
/// the test would only cost a round trip to the server, or a whole second when its first packet
/// is lost on the way. All that time the other computer's router moves on from the port that it
/// has told, and the two computers find each other later or not at all.
pub async fn socket_for(server: &str) -> ResultType<(Arc<UdpSocket>, SocketAddr)> {
    let found = timeout(Duration::from_secs(1), tokio::net::lookup_host(server)).await;
    let mut addrs: Vec<SocketAddr> = match found {
        Ok(Ok(addrs)) => addrs.collect(),
        _ => Vec::new(),
    };
    addrs.dedup();
    if let [addr] = addrs[..] {
        let socket = UdpSocket::bind(Config::get_any_listen_addr(addr.is_ipv4())).await?;
        return Ok((Arc::new(socket), addr));
    }
    new_direct_udp_for(server).await
}

/// The port the server sees for a socket that is opened now.
async fn port_now(server: &str) -> Option<u16> {
    let (socket, addr) = new_direct_udp_for_unverified(server).await.ok()?;
    let mut msg = RendezvousMessage::new();
    msg.set_test_nat_request(TestNatRequest::default());
    let data = msg.write_to_bytes().ok()?;
    let mut buf = [0u8; 1500];
    for _ in 0..3 {
        socket.send_to(&data, addr).await.ok()?;
        let Ok(Ok((n, from))) = timeout(Duration::from_millis(250), socket.recv_from(&mut buf)).await else {
            continue;
        };
        if from != addr {
            continue;
        }
        if let Ok(msg) = RendezvousMessage::parse_from_bytes(&buf[..n]) {
            if let Some(rendezvous_message::Union::TestNatResponse(r)) = msg.union {
                return u16::try_from(r.port).ok();
            }
        }
    }
    None
}

/// The same, for a request that is sent once more: by then the router has moved on, and the other
/// computer looks for this one around the port it is told. None if the server does not answer
/// in time; the port that was told before is better than waiting.
pub async fn port_lately(server: &str) -> Option<u16> {
    let port = timeout(Duration::from_millis(300), port_now(server)).await;
    port.ok().flatten().filter(|port| *port > 0)
}

/// Notes in the log which ports this computer's router hands out at the moment, and how quickly
/// it moves on: what is needed to see why a direct way was not found through it.
async fn watch_ports(server: String) {
    let show = |p: Option<u16>| p.map_or("-".to_owned(), |p| p.to_string());
    // Two at the same moment: what the router hands out one after the other.
    let (a, b) = tokio::join!(port_now(&server), port_now(&server));
    sleep(Duration::from_secs(1)).await;
    let (c, d) = tokio::join!(port_now(&server), port_now(&server));
    log::info!(
        "router: new sockets got the ports {} and {}, a second later {} and {}",
        show(a),
        show(b),
        show(c),
        show(d)
    );
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn ports_nearest_first_then_again() {
        let all: Vec<_> = (0..ports_around(2, 4)).map(|n| port_around(5000, 4, n)).collect();
        let want = [5001, 4999, 5002, 4998, 5003, 4997, 5004, 4996, 5001, 4999, 5002, 4998];
        assert_eq!(all, want.iter().map(|p| Some(*p)).collect::<Vec<_>>());
        // Once only, where the last searches were in vain.
        assert_eq!(ports_around(0, AROUND_IN_VAIN), 2 * AROUND_IN_VAIN as u32);
        assert_eq!(port_around(5000, 2, 3), Some(4998));
        // No ports below 1024 or above 65535.
        assert_eq!(port_around(1024, 4, 1), None);
        assert_eq!(port_around(65535, 4, 0), None);
        assert_eq!(port_around(65535, 4, 1), Some(65534));
    }

    #[test]
    fn three_in_vain() {
        let ip: IpAddr = "192.0.2.7".parse().unwrap();
        assert_eq!(in_vain(ip), 0);
        for _ in 0..3 {
            note_outcome(ip, false);
        }
        assert_eq!(in_vain(ip), IN_VAIN);
        note_outcome(ip, true);
        assert_eq!(in_vain(ip), 0);
    }

    #[test]
    fn packets() {
        let q = packet(&QUESTION, 77);
        assert_eq!(number(&q, &QUESTION), Some(77));
        assert_eq!(number(&q, &ANSWER), None);
        assert_eq!(number(&q[..11], &QUESTION), None);
    }
}
''',
    "src/zy_router.rs": r'''//! ZyDesk: asks the router at home to let a connection in (UPnP).
//!
//! Some routers, mostly those of companies, give every destination an outside port of its own. Nobody
//! can say beforehand from which port the packets of a computer behind such a router are going to
//! come, and the router of the other computer throws them away. So that other router is asked to
//! keep one port open for the short time in which the connection is made. Nearly every router for
//! homes can do that; games and telephone programs have been using it for twenty years.
//!
//! Often there are two of them, one behind the other: the box of the carrier and a router of one's
//! own. Then the second one has to open the port too, for the first one.
//!
//! Only routers in the own networks are asked, only for the port of the connection that is being
//! made, and the port is closed again as soon as the connection stands or has failed.

use hbb_common::{
    lazy_static::lazy_static,
    log,
    tokio::{
        self,
        io::{AsyncReadExt, AsyncWriteExt},
        net::{TcpStream, UdpSocket},
        time::{sleep_until, timeout, Duration, Instant},
    },
};
use std::{
    net::{Ipv4Addr, SocketAddr, SocketAddrV4},
    sync::Mutex,
};

/// Where every router that can do this listens.
const EVERYONE: SocketAddrV4 = SocketAddrV4::new(Ipv4Addr::new(239, 255, 255, 250), 1900);
/// What to ask for. Not every router answers to all of them.
const KINDS: [&str; 4] = [
    "urn:schemas-upnp-org:device:InternetGatewayDevice:1",
    "urn:schemas-upnp-org:device:InternetGatewayDevice:2",
    "urn:schemas-upnp-org:service:WANIPConnection:1",
    "urn:schemas-upnp-org:service:WANPPPConnection:1",
];
/// Routers answer within a second, that is what "MX: 1" asks of them.
const SEARCH: Duration = Duration::from_millis(1600);
const ASK_AGAIN: Duration = Duration::from_millis(300);
/// The router behind the first one is asked by its address, and nearly always answers at once.
const SEARCH_NEXT: Duration = Duration::from_millis(1300);
const MOST_ROUTERS: usize = 3;
const ANSWER: Duration = Duration::from_secs(2);
/// No honest answer is longer than this.
const MOST_BYTES: usize = 128 * 1024;
/// For how long the routers that were found are asked directly, without searching; and for how long
/// if there seems to be another one that did not answer.
const KNOWN_FOR: Duration = Duration::from_secs(3600);
const HALF_KNOWN_FOR: Duration = Duration::from_secs(300);
/// The router closes the port by itself after this many seconds, should the program not get to it.
const LEASE: u32 = 120;

#[derive(Clone, Debug, PartialEq)]
struct Router {
    /// Whom it lets in: this computer's address in its network, or that of the router before it.
    ours: Ipv4Addr,
    at: SocketAddrV4,
    /// Kind and path of what can be asked to open a port. A router that dials in has one for each
    /// way of being connected, and only one of them works.
    services: Vec<(String, String)>,
}

lazy_static! {
    /// The routers that were found last, the nearest first, this computer's address then, and until
    /// when that holds.
    static ref KNOWN: Mutex<Option<(Ipv4Addr, Vec<Router>, Instant)>> = Default::default();
}

/// An open port. Closed again when this is dropped.
pub struct Opening {
    routers: Vec<Router>,
    port: u16,
}

impl Drop for Opening {
    fn drop(&mut self) {
        let (routers, port) = (std::mem::take(&mut self.routers), self.port);
        if routers.is_empty() {
            return;
        }
        // On its own, because the session and everything that runs for it may be ending right now.
        std::thread::spawn(move || {
            if let Ok(rt) = tokio::runtime::Builder::new_current_thread()
                .enable_all()
                .build()
            {
                rt.block_on(async {
                    for router in routers.iter().rev() {
                        close(router, port).await;
                    }
                });
            }
        });
    }
}

/// Opens UDP `port` on the router for this computer, and on the one behind it if there is one.
/// `None` when there is no router that can.
pub async fn open(toward: SocketAddr, port: u16) -> Option<Opening> {
    let ours = our_address(toward).await?;
    if !ours.is_private() {
        return None;
    }
    let began = Instant::now();
    let mut opening = Opening {
        routers: Vec::new(),
        port,
    };
    let known = KNOWN.lock().unwrap().clone();
    if let Some((then, routers, until)) = known {
        if then == ours && began < until {
            let n = routers.len();
            for router in routers {
                match open_on(router, port).await {
                    Some(router) => opening.routers.push(router),
                    None => break,
                }
            }
            let done = opening.routers.len();
            if done < n {
                // Something has changed: search again, now or the next time.
                *KNOWN.lock().unwrap() = None;
            }
            if done > 0 {
                log::info!("router: {done} of {n} asked, port open, {:?} used", began.elapsed());
                return Some(opening);
            }
        }
    }
    let mut client = ours;
    let mut next = None;
    while opening.routers.len() < MOST_ROUTERS {
        let socket = match hbb_common::udp::zy_multicast_from(ours) {
            Ok(socket) => socket,
            Err(err) => {
                log::debug!("router: no search from this network: {err}");
                break;
            }
        };
        // Some answer from another port than they were asked on, which the routers in between would
        // not let in. So these open the port of the question too, until there is an answer.
        let mut question = Opening {
            routers: Vec::new(),
            port: socket.local_addr().ok()?.port(),
        };
        for router in &opening.routers {
            if let Some(router) = open_on(router.clone(), question.port).await {
                question.routers.push(router);
            }
        }
        let Some(router) = find(&socket, client, next).await else {
            break;
        };
        let Some(router) = open_on(router, port).await else {
            log::info!("router: found, but it opens no ports");
            break;
        };
        let outside = outside(&router).await;
        opening.routers.push(router);
        match outside {
            // Its own outside address is one of a private network, so there is another router.
            Some(address) if address.is_private() && address != client => {
                client = address;
                next = Some(address);
            }
            _ => {
                next = None;
                break;
            }
        }
    }
    let n = opening.routers.len();
    if n == 0 {
        return None;
    }
    let all = next.is_none() || n == MOST_ROUTERS;
    let until = Instant::now() + if all { KNOWN_FOR } else { HALF_KNOWN_FOR };
    *KNOWN.lock().unwrap() = Some((ours, opening.routers.clone(), until));
    log::info!("router: {n} found, port open, {:?} used", began.elapsed());
    Some(opening)
}

/// This computer's address on the way to `toward`. Nothing is sent.
async fn our_address(toward: SocketAddr) -> Option<Ipv4Addr> {
    let socket = UdpSocket::bind((Ipv4Addr::UNSPECIFIED, 0)).await.ok()?;
    socket.connect(toward).await.ok()?;
    match socket.local_addr().ok()? {
        SocketAddr::V4(a) => Some(*a.ip()),
        _ => None,
    }
}

/// The router with the service that did it, once the port is open.
async fn open_on(mut router: Router, port: u16) -> Option<Router> {
    for i in 0..router.services.len() {
        let (kind, path) = router.services[i].clone();
        for lease in [LEASE, 0] {
            // Some routers know only ports that stay open until they are closed.
            let wish = format!(
                "<NewRemoteHost></NewRemoteHost><NewExternalPort>{port}</NewExternalPort>\
                 <NewProtocol>UDP</NewProtocol><NewInternalPort>{port}</NewInternalPort>\
                 <NewInternalClient>{}</NewInternalClient><NewEnabled>1</NewEnabled>\
                 <NewPortMappingDescription>ZyDesk</NewPortMappingDescription>\
                 <NewLeaseDuration>{lease}</NewLeaseDuration>",
                router.ours
            );
            match ask(router.at, &path, &kind, "AddPortMapping", &wish).await {
                Some((200, _)) => {
                    router.services.swap(0, i);
                    router.services.truncate(1);
                    return Some(router);
                }
                Some((_, answer)) => log::debug!(
                    "router: port not opened, error {}",
                    between(&answer, "errorCode").unwrap_or("?")
                ),
                // It does not answer; asking for the same with other words will not help.
                None => break,
            }
        }
    }
    None
}

async fn close(router: &Router, port: u16) {
    if let Some((kind, path)) = router.services.first() {
        let wish = format!(
            "<NewRemoteHost></NewRemoteHost><NewExternalPort>{port}</NewExternalPort>\
             <NewProtocol>UDP</NewProtocol>"
        );
        ask(router.at, path, kind, "DeletePortMapping", &wish).await;
    }
}

/// The router's outside address.
async fn outside(router: &Router) -> Option<Ipv4Addr> {
    let (kind, path) = router.services.first()?;
    let (200, answer) = ask(router.at, path, kind, "GetExternalIPAddress", "").await? else {
        return None;
    };
    between(&answer, "NewExternalIPAddress")?.parse().ok()
}

/// Searches for a router that opens ports for `client`: in the own network, or, with `next`, the
/// outside address of a router, in the network that one is in. The router there nearly always has
/// the first address, or else the last one.
async fn find(socket: &UdpSocket, client: Ipv4Addr, next: Option<Ipv4Addr>) -> Option<Router> {
    let whom: Vec<SocketAddrV4> = match next {
        None => vec![EVERYONE],
        Some(address) => {
            let [a, b, c, _] = address.octets();
            [1, 254]
                .iter()
                .map(|d| Ipv4Addr::new(a, b, c, *d))
                .filter(|router| *router != address)
                .map(|router| SocketAddrV4::new(router, EVERYONE.port()))
                .collect()
        }
    };
    let until = Instant::now() + if next.is_some() { SEARCH_NEXT } else { SEARCH };
    let mut again = Some(Instant::now() + ASK_AGAIN);
    search(socket, &whom).await;
    let mut seen: Vec<String> = Vec::new();
    let mut data = [0u8; 2048];
    loop {
        tokio::select! {
            _ = sleep_until(until) => return None,
            _ = sleep_until(again.unwrap_or(until)), if again.is_some() => {
                again = None;
                search(socket, &whom).await;
            }
            got = socket.recv_from(&mut data) => {
                let Ok((n, SocketAddr::V4(from))) = got else {
                    tokio::time::sleep(Duration::from_millis(10)).await;
                    continue;
                };
                if next.is_some() && !whom.iter().any(|w| w.ip() == from.ip()) {
                    continue;
                }
                let answer = String::from_utf8_lossy(&data[..n]).into_owned();
                let Some(location) = header(&answer, "location") else {
                    continue;
                };
                if seen.len() >= 8 || seen.iter().any(|s| s == location) {
                    continue;
                }
                seen.push(location.to_owned());
                if let Some((at, path)) = address(location, *from.ip()) {
                    if let Some(router) = describe(client, at, &path).await {
                        return Some(router);
                    }
                }
            }
        }
    }
}

async fn search(socket: &UdpSocket, whom: &[SocketAddrV4]) {
    for to in whom {
        for kind in KINDS {
            let question = format!(
                "M-SEARCH * HTTP/1.1\r\nHOST: {to}\r\nMAN: \"ssdp:discover\"\r\nMX: 1\r\nST: {kind}\r\n\r\n"
            );
            socket.send_to(question.as_bytes(), to).await.ok();
        }
    }
}

/// Host, port and path of an address like `http://192.168.1.1:5000/desc.xml`, but only when it
/// leads to `from`: whoever answers is asked, and nobody else.
fn address(url: &str, from: Ipv4Addr) -> Option<(SocketAddrV4, String)> {
    let head = url.get(..7)?;
    if !head.eq_ignore_ascii_case("http://") || !from.is_private() {
        return None;
    }
    let rest = &url[7..];
    let cut = rest.find('/').unwrap_or(rest.len());
    let at: SocketAddrV4 = if rest[..cut].contains(':') {
        rest[..cut].parse().ok()?
    } else {
        SocketAddrV4::new(rest[..cut].parse().ok()?, 80)
    };
    if *at.ip() != from || !fine_path(&rest[cut..]) {
        return None;
    }
    Some((at, if cut < rest.len() { rest[cut..].to_owned() } else { "/".to_owned() }))
}

fn fine_path(path: &str) -> bool {
    path.len() < 1024 && path.bytes().all(|b| b.is_ascii_graphic())
}

/// Reads what the router says about itself.
async fn describe(ours: Ipv4Addr, at: SocketAddrV4, path: &str) -> Option<Router> {
    let question = format!("GET {path} HTTP/1.1\r\nHost: {at}\r\nConnection: close\r\n\r\n");
    let (200, text) = http(at, &question).await? else {
        return None;
    };
    let (base, folder) = match between(&text, "URLBase").and_then(|b| address(b, *at.ip())) {
        Some((base, path)) => (base, path),
        None => (at, path.to_owned()),
    };
    let folder = &folder[..folder.rfind('/')? + 1];
    let mut services = Vec::new();
    for service in text.split("<service>").skip(1) {
        let (Some(kind), Some(way)) = (between(service, "serviceType"), between(service, "controlURL")) else {
            continue;
        };
        let known = kind.contains(":service:WANIPConnection:") || kind.contains(":service:WANPPPConnection:");
        if !known || !fine_path(kind) || kind.contains(['"', '<', '&']) || services.len() >= 6 {
            continue;
        }
        let mut ways = Vec::new();
        if way.contains("://") {
            // On another port it would need an address of its own; no router does that.
            if let Some((there, path)) = address(way, *at.ip()) {
                if there == base {
                    ways.push(path);
                }
            }
        } else {
            // Without a slash in front it belongs to the folder of the description, but most
            // programs, and so most routers, take it to start at the top.
            ways.push(format!("/{}", way.trim_start_matches('/')));
            if !way.starts_with('/') && folder != "/" {
                ways.push(format!("{folder}{way}"));
            }
        }
        for way in ways {
            if fine_path(&way) {
                services.push((kind.to_owned(), way));
            }
        }
    }
    if services.is_empty() {
        return None;
    }
    Some(Router { ours, at: base, services })
}

/// Status and text of the answer to one of the router's own commands.
async fn ask(at: SocketAddrV4, path: &str, kind: &str, command: &str, wish: &str) -> Option<(u16, String)> {
    let body = format!(
        "<?xml version=\"1.0\"?>\r\n<s:Envelope xmlns:s=\"http://schemas.xmlsoap.org/soap/envelope/\" \
         s:encodingStyle=\"http://schemas.xmlsoap.org/soap/encoding/\"><s:Body><u:{command} \
         xmlns:u=\"{kind}\">{wish}</u:{command}></s:Body></s:Envelope>\r\n"
    );
    let question = format!(
        "POST {path} HTTP/1.1\r\nHost: {at}\r\nConnection: close\r\nContent-Type: text/xml; charset=\"utf-8\"\r\n\
         SOAPAction: \"{kind}#{command}\"\r\nContent-Length: {}\r\n\r\n{body}",
        body.len()
    );
    http(at, &question).await
}

async fn http(at: SocketAddrV4, question: &str) -> Option<(u16, String)> {
    timeout(ANSWER, async {
        let mut tcp = TcpStream::connect(at).await.ok()?;
        tcp.write_all(question.as_bytes()).await.ok()?;
        let mut all = Vec::new();
        let mut part = [0u8; 4096];
        loop {
            let n = tcp.read(&mut part).await.unwrap_or(0);
            all.extend_from_slice(&part[..n]);
            let answer = answer(&all, n == 0);
            if answer.is_some() || n == 0 || all.len() > MOST_BYTES {
                return answer;
            }
        }
    })
    .await
    .ok()?
}

/// Status and text, once everything is there. `ended`: nothing more is going to come.
fn answer(all: &[u8], ended: bool) -> Option<(u16, String)> {
    let cut = all.windows(4).position(|w| w == b"\r\n\r\n")?;
    let head = String::from_utf8_lossy(&all[..cut]).into_owned();
    let status = head.split_whitespace().nth(1)?.parse().ok()?;
    let body = &all[cut + 4..];
    let text = |b: &[u8]| Some((status, String::from_utf8_lossy(b).into_owned()));
    if header(&head, "transfer-encoding").map_or(false, |v| v.to_ascii_lowercase().contains("chunked")) {
        let mut whole = Vec::new();
        let mut rest = body;
        loop {
            let line = rest.windows(2).position(|w| w == b"\r\n");
            let size = line.and_then(|l| {
                let size = std::str::from_utf8(&rest[..l]).ok()?;
                usize::from_str_radix(size.split(';').next()?.trim(), 16).ok()
            });
            match (line, size) {
                (Some(_), Some(0)) => return text(&whole),
                (Some(l), Some(size)) if size <= MOST_BYTES && rest.len() >= l + 2 + size + 2 => {
                    whole.extend_from_slice(&rest[l + 2..l + 2 + size]);
                    rest = &rest[l + 4 + size..];
                }
                _ => return if ended { text(&whole) } else { None },
            }
        }
    }
    match header(&head, "content-length").and_then(|v| v.parse::<usize>().ok()) {
        Some(size) if body.len() >= size => text(&body[..size]),
        _ if ended => text(body),
        _ => None,
    }
}

/// The value of a line like `Name: value`.
fn header<'a>(text: &'a str, name: &str) -> Option<&'a str> {
    text.lines().skip(1).find_map(|line| {
        let (key, value) = line.split_once(':')?;
        key.trim().eq_ignore_ascii_case(name).then(|| value.trim())
    })
}

fn between<'a>(text: &'a str, tag: &str) -> Option<&'a str> {
    let open = format!("<{tag}>");
    let start = text.find(&open)? + open.len();
    let end = text[start..].find(&format!("</{tag}>"))?;
    Some(text[start..start + end].trim())
}

#[cfg(test)]
mod tests {
    use super::*;

    const HOME: Ipv4Addr = Ipv4Addr::new(192, 168, 1, 1);

    #[test]
    fn only_the_router_that_answered_is_asked() {
        let fine = |url| address(url, HOME).map(|(at, path)| (at.port(), path));
        assert_eq!(fine("http://192.168.1.1:5000/desc.xml"), Some((5000, "/desc.xml".to_owned())));
        assert_eq!(fine("HTTP://192.168.1.1/a/b.xml"), Some((80, "/a/b.xml".to_owned())));
        assert_eq!(fine("http://192.168.1.1:49152"), Some((49152, "/".to_owned())));
        for bad in ["http://192.168.1.2:5000/desc.xml", "http://example.com/desc.xml", "https://192.168.1.1/x", "http://192.168.1.1:5000/a b",
                    "http://192.168.1.1:99999/x", "http://", "ftp://192.168.1.1/x", "http://192.168.1.1:5000/a\r\nX: y", "", "http://é"] {
            assert_eq!(fine(bad), None, "{bad}");
        }
        assert!(address("http://8.8.8.8:80/x", Ipv4Addr::new(8, 8, 8, 8)).is_none());
    }

    #[test]
    fn answers_are_read_whole_or_not_at_all() {
        let long = b"HTTP/1.1 200 OK\r\nContent-Length: 5\r\n\r\nhello";
        for n in 0..long.len() {
            assert_eq!(answer(&long[..n], false), None, "{n}");
        }
        assert_eq!(answer(long, false), Some((200, "hello".to_owned())));
        let parts = b"HTTP/1.1 500 Error\r\nTransfer-Encoding: Chunked\r\n\r\n3\r\nabc\r\nA;x=y\r\n0123456789\r\n0\r\n\r\n";
        for n in 0..parts.len() - 2 {
            assert_eq!(answer(&parts[..n], false), None, "{n}");
        }
        assert_eq!(answer(parts, false), Some((500, "abc0123456789".to_owned())));
        assert_eq!(answer(b"HTTP/1.0 200 OK\r\n\r\nno length", false), None);
        assert_eq!(answer(b"HTTP/1.0 200 OK\r\n\r\nno length", true), Some((200, "no length".to_owned())));
        assert_eq!(answer(b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\nffffffffffffffff\r\nx", true), Some((200, String::new())));
        assert_eq!(answer(b"nonsense", true), None);
    }

    #[test]
    fn headers_and_tags() {
        let text = "HTTP/1.1 200 OK\r\nCache-Control: max-age=120\r\nLOCATION:http://192.168.1.1:80/x\r\n";
        assert_eq!(header(text, "location"), Some("http://192.168.1.1:80/x"));
        assert_eq!(header(text, "server"), None);
        assert_eq!(between("<a> 1 </a>", "a"), Some("1"));
        assert_eq!(between("<a>1", "a"), None);
    }
}
''',
    "src/zy_relay.rs": r'''//! ZyDesk: the way to the relay. TCP and UDP are both tried and UDP is preferred, because zy_link.rs
//! copes with lost packets and short interruptions far better than TCP does, and nothing piles up
//! on the way; a relay or a network that knows no UDP leaves it at TCP.

use crate::zy_link::{self, Net};
use hbb_common::{
    anyhow::anyhow,
    bail,
    config::{use_ws, Config, CONNECT_TIMEOUT},
    log,
    socket_client::{connect_tcp, ipv4_to_ipv6},
    tcp::FramedStream,
    tokio::{
        self,
        net::UdpSocket,
        time::{sleep, sleep_until, Duration, Instant},
    },
    udp::FramedSocket,
    ResultType, Stream,
};
use std::sync::Arc;
/// TCP that connects faster than this has a short line.
const LONG_LINE: Duration = Duration::from_millis(80);
/// And this fast it is only between two computers of the same network, which loses next to nothing.
const SAME_NETWORK: Duration = Duration::from_millis(5);
/// How long a connection that is ready waits for a better one that is still being tried.
pub const GIVE_WAY: Duration = Duration::from_millis(1500);
const GIVE_WAY_SHORT: Duration = Duration::from_millis(400);
const UDP_TIMEOUT: Duration = Duration::from_secs(5);
const RECEIVE_BUFFER: usize = 1024 * 1024;

/// For a direct TCP connection that stands: waits a moment while UDP is being tried as well. With
/// TCP every lost packet stops the picture for a moment, on a short line too; zy_link.rs makes it
/// good before anyone sees it. `began` is when connecting started.
pub async fn give_way_to_udp(began: Instant) {
    let took = began.elapsed();
    if took < SAME_NETWORK || !crate::common::get_udp_punch_enabled() {
        return;
    }
    sleep(if took < LONG_LINE { GIVE_WAY_SHORT } else { GIVE_WAY }).await;
}

/// A connection to the relay, and what to call it: "Relay" is TCP.
pub async fn connect(relay_server: String, ipv4: bool) -> ResultType<(Stream, &'static str)> {
    let mut tcp = Box::pin(connect_tcp(
        ipv4_to_ipv6(relay_server.clone(), ipv4),
        CONNECT_TIMEOUT,
    ));
    if use_ws() {
        return Ok((tcp.await?, "WebSocket"));
    }
    if Config::is_proxy()
        || crate::common::is_udp_disabled()
        || !crate::common::get_udp_punch_enabled()
    {
        return Ok((tcp.await?, "Relay"));
    }
    let started = Instant::now();
    let mut udp = Box::pin(connect_udp(&relay_server));
    let mut udp_failed = false;
    let mut over_tcp = None;
    let mut until = started + Duration::from_millis(CONNECT_TIMEOUT);
    loop {
        tokio::select! {
            connected = &mut udp, if !udp_failed => match connected {
                Ok(stream) => {
                    log::info!("relay over UDP, {:?} used", started.elapsed());
                    return Ok((stream, "UDP"));
                }
                Err(err) => {
                    log::info!("no relay over UDP: {err}");
                    udp_failed = true;
                    match over_tcp.take() {
                        Some(Ok(stream)) => return Ok((stream, "Relay")),
                        Some(Err(err)) => return Err(err),
                        None => {}
                    }
                }
            },
            connected = &mut tcp, if over_tcp.is_none() => {
                if udp_failed {
                    return Ok((connected?, "Relay"));
                }
                if connected.is_ok() {
                    let short = started.elapsed() < LONG_LINE;
                    until = Instant::now() + if short { GIVE_WAY_SHORT } else { GIVE_WAY };
                }
                over_tcp = Some(connected);
            }
            _ = sleep_until(until) => {
                log::info!("no answer from the relay over UDP, TCP is used");
                match over_tcp {
                    Some(connected) => return Ok((connected?, "Relay")),
                    None => bail!("Timeout"),
                }
            }
        }
    }
}

/// A socket like this one, with room for what arrives while the program is busy. The usual 64 kB
/// hold some fifty packets, and what does not fit is lost.
pub async fn roomy(socket: Arc<UdpSocket>) -> Arc<UdpSocket> {
    let Ok(mut addr) = socket.local_addr() else {
        return socket;
    };
    addr.set_port(0);
    match FramedSocket::new_reuse(addr, false, RECEIVE_BUFFER).await {
        Ok(FramedSocket::Direct(framed)) => Arc::new(framed.into_inner()),
        _ => socket,
    }
}

async fn connect_udp(relay_server: &str) -> ResultType<Stream> {
    let addr = tokio::net::lookup_host(relay_server)
        .await?
        .min_by_key(|addr| addr.is_ipv6())
        .ok_or_else(|| anyhow!("no address for the relay"))?;
    let any = Config::get_any_listen_addr(addr.is_ipv4());
    let FramedSocket::Direct(framed) = FramedSocket::new_reuse(any, false, RECEIVE_BUFFER).await?
    else {
        bail!("not a plain UDP socket");
    };
    let socket = framed.into_inner();
    socket.connect(addr).await?;
    let local_addr = socket.local_addr()?;
    let stream =
        zy_link::open(Net::to_server(socket), zy_link::CLIENT, true, UDP_TIMEOUT).await?;
    Ok(Stream::Tcp(FramedStream::from(stream, local_addr)))
}
''',
    "src/zy_sharp.rs": r'''//! Decides how coarse every single picture is, for the encoder that leaves that to us: AV1 on the
//! processor.
//!
//! What graphics chips make of a page that scrolls is often a whole new picture every time. That is
//! more than a narrow line carries, so it comes late, or blurred, or both. AV1 as the program sets
//! it up knows windows and text: it finds what has only moved, and a page that scrolls takes a few
//! kilobytes for each picture. But its own control of the data rate is made for films. It keeps
//! pictures coarse for seconds after the whole screen has changed once, and it takes the first
//! picture after a rest for a chance to send as much as in all that time.
//!
//! So here it is decided for each picture how coarse it is:
//!
//! - `Look` finds out what is new in it: neither as it was before nor only moved up or down, and
//!   how much there is to see in that. This tells how big the picture is going to be;
//! - `Sharp` takes the finest step with which it still arrives in time;
//! - when a page flies past so fast that even the coarsest step takes too long, what is new is made
//!   soft before it is encoded. Nobody can read it then, and it takes half as much, or a quarter;
//! - when the screen rests, what the viewer has is compared with what is there (`Seen`), and what had
//!   to be coarse is made sharp from top to bottom, as much at once as there is room for. To make
//!   everything a little sharper again and again would take half as much again;
//! - in the end what the encoder has left out is sent once more.

use std::ops::Range;
use std::time::{Duration, Instant};

/// What a picture has that the one before it had not.
#[derive(Debug, Default, Clone, Copy, PartialEq)]
pub struct Change {
    /// The part of the screen that is different.
    pub differs: f32,
    /// The part of it that is new: different, and not only moved up or down.
    pub new: f32,
    /// By how many lines the rest has moved.
    pub moved: i32,
    /// How many bytes what is new is going to take at the step `MIDDLE`.
    pub worth: f32,
}

/// Compares each picture with the one before it.
///
/// The screen is cut into strips from top to bottom. Of each line of a strip only a mark is kept, a
/// number that is a different one as soon as a single point is. Lines that have moved are found by
/// their marks, and that takes less than a millisecond for the whole screen.
#[derive(Default)]
pub struct Look {
    width: usize,
    height: usize,
    now: Vec<u32>,
    before: Vec<u32>,
    /// Where a mark is found in the picture before: line + 1, 0 for nowhere, `TWICE` for several.
    places: Vec<u16>,
    votes: Vec<u16>,
    /// Which bands of `BAND` lines are different.
    bands: Vec<bool>,
    /// Where each line of a strip was in the picture before, from 1 on; 0 if it is new.
    from: Vec<u32>,
    /// Which of them the viewer has soft, and how many of these are still on the screen.
    soft: Vec<bool>,
    softs: usize,
}

const TWICE: u16 = u16::MAX;
/// The screen is made sharp in bands of so many lines.
pub const BAND: usize = 64;

impl Look {
    const STRIPS: usize = 16;
    const PLACES: usize = 4096;
    /// Bytes for each point with a different neighbor, and for each with a nearly equal one. The
    /// rest, the areas of one color, takes nothing. Measured with pages of text, tables and photos.
    const EDGE: f32 = 0.53;
    const SOFT: f32 = 0.017;

    /// `luma`: the brightness of the points, `stride` bytes from one line to the next.
    pub fn at(&mut self, luma: &[u8], stride: usize, width: usize, height: usize) -> Change {
        let part = width / Self::STRIPS / 8 * 8;
        self.bands.clear();
        self.bands.resize(height.div_ceil(BAND), false);
        self.from.clear();
        self.softs = 0;
        if part == 0 || height == 0 || height >= TWICE as usize || luma.len() < stride * height {
            self.width = 0;
            self.bands.fill(true);
            let worth = (width * height) as f32 * 0.05;
            return Change { differs: 1.0, new: 1.0, moved: 0, worth };
        }
        let of = |s: usize| Self::strips(width, s, s + 1);
        std::mem::swap(&mut self.now, &mut self.before);
        self.now.clear();
        for line in luma.chunks(stride).take(height) {
            for s in 0..Self::STRIPS {
                self.now.push(mark(&line[of(s)]));
            }
        }
        let first = self.width != width || self.height != height;
        self.width = width;
        self.height = height;
        let differs = if first {
            self.now.len()
        } else {
            self.now.iter().zip(&self.before).filter(|(a, b)| a != b).count()
        };
        let moved = if first || differs * 50 < self.now.len() {
            0
        } else {
            self.moved()
        };
        let mut change = Change { moved, ..Default::default() };
        let (mut new, mut edges, mut soft) = (0, 0, 0);
        for i in 0..self.now.len() {
            let mark = self.now[i];
            if !first {
                let mut there = i;
                if mark != self.before[i] {
                    self.bands[i / Self::STRIPS / BAND] = true;
                    there = (i as i64 + moved as i64 * Self::STRIPS as i64) as usize;
                }
                if (moved != 0 || there == i) && self.before.get(there) == Some(&mark) {
                    self.from.push(there as u32 + 1);
                    self.softs += (self.soft.get(there) == Some(&true)) as usize;
                    continue;
                }
            }
            self.from.push(0);
            new += 1;
            let at = i / Self::STRIPS * stride;
            let strip = of(i % Self::STRIPS);
            let (e, s) = busy(&luma[at + strip.start..at + strip.end]);
            edges += e;
            soft += s;
        }
        let all = self.now.len() as f32;
        change.differs = differs as f32 / all;
        change.new = new as f32 / all;
        change.worth = edges as f32 * Self::EDGE + soft as f32 * Self::SOFT;
        change
    }

    /// The points from one strip up to another one. The last one may be a little wider, up to the edge.
    fn strips(width: usize, first: usize, end: usize) -> Range<usize> {
        let part = width / Self::STRIPS / 8 * 8;
        first * part..if end == Self::STRIPS { width } else { end * part }
    }

    /// What is new goes soft or not, and what was soft stays so wherever it has moved to, but for so
    /// many lines from the top.
    fn settle(&mut self, soften: bool, sharp: usize) {
        if !soften && self.softs == 0 {
            self.soft.clear();
            return;
        }
        let before = std::mem::take(&mut self.soft);
        let mut sharp = sharp;
        self.softs = 0;
        for &from in &self.from {
            let mut soft = soften;
            if from > 0 {
                soft = before.get(from as usize - 1) == Some(&true);
                if soft && sharp > 0 {
                    sharp -= 1;
                    soft = false;
                }
            }
            self.soft.push(soft);
            self.softs += soft as usize;
        }
    }

    /// These bands have been made sharp, or everything if there is nothing in the list.
    fn sharpened(&mut self, bands: &[bool]) {
        for (i, soft) in self.soft.iter_mut().enumerate() {
            if *soft && *bands.get(i / Self::STRIPS / BAND).unwrap_or(&true) {
                *soft = false;
                self.softs -= 1;
            }
        }
    }

    /// By how many lines most of what differs has moved; 0 if nothing of the kind is found.
    fn moved(&mut self) -> i32 {
        let height = self.height as i32;
        self.votes.clear();
        self.votes.resize(self.height * 2, 0);
        let mut asked = 0;
        for s in 0..Self::STRIPS {
            let differs =
                |y: usize| self.now[y * Self::STRIPS + s] != self.before[y * Self::STRIPS + s];
            if (0..self.height).filter(|&y| differs(y)).count() < self.height / 16 {
                continue;
            }
            self.places.clear();
            self.places.resize(Self::PLACES, 0);
            for y in 0..self.height {
                let place = &mut self.places[place(self.before[y * Self::STRIPS + s])];
                *place = if *place == 0 { y as u16 + 1 } else { TWICE };
            }
            for y in (0..self.height).filter(|&y| differs(y)) {
                let mark = self.now[y * Self::STRIPS + s];
                let at = self.places[place(mark)];
                // An empty line looks like many others and says nothing.
                if at == TWICE {
                    continue;
                }
                asked += 1;
                if at != 0 && self.before[(at as usize - 1) * Self::STRIPS + s] == mark {
                    let vote = &mut self.votes[(at as i32 - 1 - y as i32 + height) as usize];
                    *vote = vote.saturating_add(1);
                }
            }
        }
        match self.votes.iter().enumerate().max_by_key(|(_, n)| **n) {
            Some((at, &n)) if n >= 16 && n as u32 * 6 > asked => at as i32 - height,
            _ => 0,
        }
    }
}

fn place(mark: u32) -> usize {
    (mark.wrapping_mul(0x9E37_79B1) >> 20) as usize
}

fn mark(points: &[u8]) -> u32 {
    const BY: u64 = 0x9E37_79B9_7F4A_7C15;
    let mut sum = 0x243F_6A88_85A3_08D3u64;
    let mut words = points.chunks_exact(8);
    for word in &mut words {
        let mut eight = [0; 8];
        eight.copy_from_slice(word);
        sum = (sum ^ u64::from_le_bytes(eight)).wrapping_mul(BY).rotate_left(29);
    }
    for &point in words.remainder() {
        sum = (sum ^ point as u64).wrapping_mul(BY).rotate_left(29);
    }
    (sum ^ sum >> 32) as u32
}

/// How many points of a line are different from the one next to them, and how many only a little.
fn busy(points: &[u8]) -> (u32, u32) {
    let (mut edges, mut soft) = (0, 0);
    // In pieces, so that the counts fit into a byte and the processor can take many at once.
    for piece in 0..points.len() / 128 + 1 {
        let from = piece * 128;
        let to = (from + 129).min(points.len());
        if to < from + 2 {
            break;
        }
        let (mut e, mut s) = (0u8, 0u8);
        for (a, b) in points[from..to - 1].iter().zip(&points[from + 1..to]) {
            let step = a.max(b) - a.min(b);
            e += (step > 4) as u8;
            s += (step > 0) as u8;
        }
        edges += e as u32;
        soft += (s - e) as u32;
    }
    (edges, soft)
}

/// The points `range` of the line `y`, each the mean of `N` x `N` points around it. `size`: the width
/// and the height of all, and the bytes from one line to the next.
fn mean<const N: usize>(
    points: &[u8],
    (width, height, stride): (usize, usize, usize),
    y: usize,
    range: Range<usize>,
    sums: &mut Vec<u16>,
    to: &mut [u8],
) {
    let first = (N - 1) / 2;
    let last = N - 1 - first;
    // what would lie outside is as it is at the edge
    let (before, after) = (first - first.min(range.start), last - last.min(width - range.end));
    let columns = range.start + before - first..range.end + last - after;
    sums.clear();
    sums.resize(range.len() + N - 1, 0);
    for line in y..y + N {
        let line = &points[line.saturating_sub(first).min(height - 1) * stride..][..width];
        for (sum, point) in sums[before..].iter_mut().zip(&line[columns.clone()]) {
            *sum += *point as u16;
        }
    }
    let end = before + columns.len();
    let (left, right) = (sums[before], sums[end - 1]);
    sums[..before].fill(left);
    sums[end..].fill(right);
    for (to, sums) in to[range].iter_mut().zip(sums.windows(N)) {
        let all: u16 = sums.iter().sum();
        *to = ((all + (N * N / 2) as u16) / (N * N) as u16) as u8;
    }
}

/// What the viewer has on the screen, compared with what is there.
pub trait Seen {
    /// How much each band needs to get sharp: for every place of 8x8 points how often its error would
    /// have to be halved, about, where it is more than so many steps of brightness. Nothing if that is
    /// not known.
    fn need(&mut self, natural: f32) -> Vec<f32>;
    /// Prepares a picture that is as the viewer has it, but for these bands. All of them if there is
    /// nothing in the list.
    fn bands(&mut self, bands: &[bool]);
    /// How many places are off by more than so many steps of brightness on average. If there are any,
    /// prepares a picture that is as the viewer has it, but for them.
    fn left_out(&mut self, limit: f32) -> usize;
}

/// What the line has room for, see `Line` in zy_smooth.rs.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Room {
    /// What it carries, in bytes a millisecond, and what a movement that lasts may take of that.
    pub rate: f32,
    pub steady: f32,
    /// Bytes that are still on their way.
    pub owed: f32,
    /// How many ms the line may be busy with one picture that nobody could foresee.
    pub one: f32,
}

/// How coarse the next picture is to be. The steps are those of AV1, from 0 to 63.
pub struct Sharp {
    look: Look,
    /// As fine as the picture is wanted, and as coarse as the coarsest part of it is.
    good: f32,
    level: f32,
    /// How many bytes that part has taken, or would have at the step `MIDDLE`.
    rough: f32,
    /// How many bytes the whole screen is worth, as far as that is known.
    whole: f32,
    /// New things take so many times what `Look` expects: a page that is there all at once, and what
    /// comes with a movement.
    trust: [f32; 2],
    /// In a film most of a picture is much like the one before. It takes this part of what it
    /// would if it was new.
    film: f32,
    /// When the last picture was taken, and what was new in it.
    last: Option<(Instant, Change)>,
    /// What is being made now, and whether it is part of a movement.
    kind: Kind,
    movement: bool,
    /// Whether what is new in it goes soft, and how much of what was soft gets sharp along with it,
    /// in bytes at the step `MIDDLE`.
    soften: bool,
    cleared: f32,
    /// How many bytes of it are for what was coarse before.
    extra: f32,
    /// How long the screen had rested before the next picture, if anybody has told.
    quiet: Option<Duration>,
    /// Whether it is to mend something.
    mends: bool,
    /// How often each band has been made sharp since something changed there, how many bytes the last
    /// ones were expected to take, and how many times more that really is.
    done: Vec<u8>,
    planned: f32,
    dear: f32,
    /// How many times more it is looked whether something was left out, and how often that was so.
    looks: u32,
    found: u32,
    /// What the pictures of movements have taken more than the steady rate until then.
    debt: f32,
    /// Since when there has been a film, and its last picture.
    filming: Option<(Instant, Instant)>,
    /// For the log: the pictures of movements, how many of them were coarser than wanted, how many
    /// had soft parts, and the sum of their steps.
    count: (u32, u32, u32, f32),
}

#[derive(Debug, Clone, Copy, PartialEq)]
enum Kind {
    /// Something new with so many bytes at the step `MIDDLE`.
    Page(f32),
    /// The same, but it goes on and on and is no scrolling.
    Film(f32),
    /// Nothing is new, it only gets sharper.
    Same,
}

/// The steps, and how many bytes something new takes there, compared with the step `MIDDLE`.
const PRICES: [(f32, f32); 15] = [
    (8.0, 2.0),
    (12.0, 1.63),
    (16.0, 1.42),
    (20.0, 1.28),
    (25.0, 1.16),
    (30.0, 1.07),
    (35.0, 1.0),
    (40.0, 0.945),
    (45.0, 0.9),
    (50.0, 0.845),
    (55.0, 0.77),
    (58.0, 0.69),
    (60.0, 0.6),
    (62.0, 0.49),
    (63.0, 0.38),
];

/// How many it takes to make a page as sharp as that that has been sent at the coarsest step, and how
/// many of them it does not take if it has been sent at this one.
const SHARPER: [(f32, f32); 10] = [
    (14.0, 1.1),
    (19.0, 0.95),
    (25.0, 0.76),
    (30.0, 0.6),
    (35.0, 0.36),
    (40.0, 0.2),
    (45.0, 0.1),
    (50.0, 0.04),
    (55.0, 0.015),
    (60.0, 0.0),
];
const SPARED: [(f32, f32); 9] = [
    (19.0, 0.95),
    (25.0, 0.78),
    (30.0, 0.68),
    (35.0, 0.59),
    (40.0, 0.5),
    (45.0, 0.42),
    (50.0, 0.33),
    (55.0, 0.17),
    (60.0, 0.0),
];

fn at(table: &[(f32, f32)], step: f32) -> f32 {
    for pair in table.windows(2) {
        let (a, b) = (pair[0], pair[1]);
        if step <= b.0 {
            return a.1 + (b.1 - a.1) * (step - a.0).max(0.0) / (b.0 - a.0);
        }
    }
    table[table.len() - 1].1
}

impl Sharp {
    const MIDDLE: f32 = 35.0;
    /// Coarser than that letters begin to break up, and little is gained by it.
    const COARSEST: f32 = 60.0;
    /// A whole new page goes soft if it would take so many times as long as it is meant to even then.
    /// Right after that it gets sharp.
    const HEAVY: f32 = 1.6;
    /// What is new in a movement goes soft if the picture would be so many ms late at the coarsest
    /// step, and until it would be no more than so many. In a film it takes so many times less then.
    const LATE: f32 = 90.0;
    const SOON: f32 = 40.0;
    const SOFTER: f32 = 2.5;
    /// If the screen has rested for less than that, two pictures belong to one movement.
    const CLOSE: Duration = Duration::from_millis(120);
    /// In a film twice the data make the picture finer by so many steps.
    const TWICE: f32 = 9.0;
    /// How many ms of the line the pictures of a movement may keep waiting, and those that make the
    /// screen sharp.
    const WAITING: f32 = 45.0;
    /// And how many ms of the steady rate may be ahead of time.
    const AHEAD: f32 = 100.0;
    /// Bytes that every picture takes.
    const LEAST: f32 = 400.0;
    /// A band that needs fewer bytes than that is left as it is, and so is one that has been made
    /// sharp so often: it does not get any better.
    const LITTLE: f32 = 200.0;
    const OFTEN: u8 = 2;
    /// After something has flown past it waits for so long: there may be more of that.
    const SETTLED: Duration = Duration::from_millis(50);
    /// So long nothing must have changed before it is looked whether something was left out, and it
    /// is looked so many times.
    const RESTED: Duration = Duration::from_millis(150);
    const LOOKS: u32 = 3;
    /// What was left out is sent as fine as that, unless it is more than so many places.
    const MENDING: u32 = 4;
    const PLACES: usize = 300;

    /// `quality`: 1.0 is the usual one, 2.0 the best.
    pub fn new(quality: f32) -> Self {
        let mut sharp = Self {
            look: Look::default(),
            good: 0.0,
            level: 0.0,
            rough: 0.0,
            whole: 100_000.0,
            trust: [1.0; 2],
            film: 1.0,
            last: None,
            kind: Kind::Same,
            movement: false,
            soften: false,
            cleared: 0.0,
            extra: 0.0,
            quiet: None,
            mends: false,
            done: vec![],
            planned: 0.0,
            dear: 1.0,
            looks: 0,
            found: 0,
            debt: 0.0,
            filming: None,
            count: (0, 0, 0, 0.0),
        };
        sharp.quality(quality);
        sharp.level = sharp.good;
        sharp
    }

    /// Another quality is wanted.
    pub fn quality(&mut self, quality: f32) {
        self.good = (25.0 - 6.0 * quality.clamp(0.05, 4.0).log2()).clamp(14.0, 48.0).round();
    }

    /// How long nothing has changed until now, right before `next`. While a picture is made, or the
    /// line is full, nobody looks: that does not count as a rest.
    pub fn rested(&mut self, quiet: Duration) {
        self.quiet = Some(quiet);
    }

    /// How coarse the next picture is to be: its brightness, and what the line has room for (`None`
    /// if that does not matter).
    pub fn next(
        &mut self,
        luma: &[u8],
        stride: usize,
        width: usize,
        height: usize,
        room: Option<Room>,
        now: Instant,
    ) -> u32 {
        let change = self.look.at(luma, stride, width, height);
        let step = self.changed(change, room, now);
        let lines = self.cleared / self.line();
        self.look.settle(self.soften, lines.round() as _);
        step
    }

    /// Whether the picture that `next` was about has soft parts, see `soften`.
    pub fn soft(&self) -> bool {
        self.look.softs > 0
    }

    /// The picture that `next` was about as it is to be sent: soft where the line cannot follow.
    /// `planes`: where the brightness and the two colors begin in `yuv`, and the bytes from one line
    /// to the next. `part`: so many points of the screen have one color, in each direction.
    pub fn soften(&self, yuv: &[u8], planes: [(usize, usize); 3], part: usize, to: &mut Vec<u8>) {
        to.clear();
        to.extend_from_slice(yuv);
        let look = &self.look;
        let mut sums = vec![];
        for (i, (start, stride)) in planes.into_iter().enumerate() {
            let part = if i == 0 { 1 } else { part };
            let (width, height) = (look.width.div_ceil(part), look.height.div_ceil(part));
            if yuv.len() < start + stride * height {
                return;
            }
            for y in 0..height {
                let soft = |s: usize| look.soft.get(y * part * Look::STRIPS + s) == Some(&true);
                let to = &mut to[start + y * stride..];
                let mut s = 0;
                while s < Look::STRIPS {
                    let first = s;
                    while s < Look::STRIPS && soft(s) {
                        s += 1;
                    }
                    if s > first {
                        let of = Look::strips(look.width, first, s);
                        let of = of.start / part..of.end.div_ceil(part);
                        let size = (width, height, stride);
                        if part == 1 {
                            mean::<4>(&yuv[start..], size, y, of, &mut sums, to);
                        } else {
                            mean::<2>(&yuv[start..], size, y, of, &mut sums, to);
                        }
                    }
                    s += 1;
                }
            }
        }
    }

    /// How many bytes one line of a strip is worth.
    fn line(&self) -> f32 {
        (self.whole / self.look.from.len().max(1) as f32).max(0.1)
    }

    /// The same, where it is known already what is new.
    pub fn changed(&mut self, change: Change, room: Option<Room>, now: Instant) -> u32 {
        let (gap, before) = match self.last.replace((now, change)) {
            Some((at, before)) => (now.saturating_duration_since(at), before),
            None => (Duration::MAX, Change::default()),
        };
        let quiet = self.quiet.take().unwrap_or(gap);
        let close = gap < Duration::MAX && quiet < Self::CLOSE;
        // Something moves on and on that is no scrolling: a film, a window that is dragged.
        let film = close && change.moved == 0 && change.new > 0.1 && before.new > 0.1;
        if film {
            self.kind = Kind::Film(change.worth);
            self.filming = Some((self.filming.map_or(now, |f| f.0), now));
        } else {
            self.kind = Kind::Page(change.worth);
            self.film = 1.0;
        }
        if change.new > 0.5 {
            self.whole = change.worth / change.new;
        }
        self.movement = close && (film || change.moved != 0 || change.new < 0.1);
        self.looks = Self::LOOKS;
        self.planned = 0.0;
        if self.look.bands.len() == self.done.len() {
            let different = self.done.iter_mut().zip(&self.look.bands).filter(|(_, new)| **new);
            different.for_each(|(done, _)| *done = 0);
        } else {
            self.done.clear();
        }
        self.cleared = 0.0;
        let bytes = match room {
            None => f32::MAX,
            // What may be on its way: more for a change that is there all at once than for a movement,
            // where the next picture follows soon. What else gets sharper along with something small
            // must not take long.
            Some(room) if !self.movement => {
                let small = change.new < 0.1 && change.moved == 0;
                let long = if small { Self::WAITING } else { room.one };
                (long * room.rate - room.owed).max(long * 0.4 * room.rate)
            }
            Some(room) => {
                let gap = gap.as_secs_f32() * 1000.0;
                // A short movement may take three times as much as one that goes on and on. That one
                // gets even, not one picture sharp and the next one blurred.
                let ahead = (Self::AHEAD * room.steady).max(1.0);
                self.debt = (self.debt.min(ahead * 1.2) - gap * room.steady).max(0.0);
                let used = self.debt / ahead;
                let times = if used < 0.5 { 3.0 - 4.0 * used } else { (1.5 - used).max(0.5) };
                let share = gap * room.steady;
                let waiting = Self::WAITING * room.rate - room.owed;
                waiting.min(share * times).max(share * 0.5)
            }
        };
        let much = self.expected(Self::COARSEST);
        self.soften = match room {
            Some(room) if self.movement => {
                let most = if self.soften { Self::SOON } else { Self::LATE };
                room.owed + much > most * room.rate
            }
            _ => much > bytes * Self::HEAVY,
        };
        let soft = self.look.softs as f32 * self.line();
        if !self.soften && soft > 0.0 {
            let may = room.map_or(f32::MAX, |room| Self::WAITING * room.rate - room.owed);
            let spare = (bytes.min(may) - much).max(0.0);
            self.cleared = (spare / self.trust() / at(&PRICES, Self::COARSEST)).min(soft);
        }
        // What is soft is not counted as coarse: it stays as it is until it is made sharp. As long as
        // there is something of the kind, a finer step would be lost on it.
        let (step, worth) = if self.soften {
            self.rough *= (1.0 - change.new).max(0.0);
            (Self::COARSEST, 0.0)
        } else if self.cleared < soft {
            (Self::COARSEST, change.worth + self.cleared)
        } else {
            (self.finest(bytes), change.worth + self.cleared)
        };
        // In a film every picture is made from the one before, so it gets sharper little by little.
        let step = if film { step.max(self.level - 3.0) } else { step };
        if self.movement {
            self.count.0 += 1;
            self.count.1 += (step > self.good + 6.0) as u32;
            self.count.2 += (self.soften || self.look.softs > 0) as u32;
            self.count.3 += step;
        }
        self.take(step, worth)
    }

    /// For the log, about the time since the last call.
    pub fn describe(&mut self) -> String {
        let (pictures, coarse, soft, steps) = std::mem::take(&mut self.count);
        let pictures = pictures.max(1) as f32;
        format!(
            ", step {:.0} (wanted {:.0}, coarser {:.0} %, soft {:.0} %), mended {}",
            steps / pictures,
            self.good,
            coarse as f32 * 100.0 / pictures,
            soft as f32 * 100.0 / pictures,
            std::mem::take(&mut self.found),
        )
    }

    /// The screen rests, since so long. How coarse the next picture is to be that `seen` has prepared,
    /// or `None` if everything is as sharp as it is wanted and nothing was left out.
    pub fn again(
        &mut self,
        room: Option<Room>,
        rested: Duration,
        seen: &mut impl Seen,
    ) -> Option<u32> {
        self.kind = Kind::Same;
        self.movement = false;
        self.soften = false;
        self.cleared = 0.0;
        self.mends = true;
        self.planned = 0.0;
        if self.soft() && rested < Self::SETTLED {
            return None;
        }
        if self.coarse() {
            if self.sharpen(room, seen) {
                return Some(self.good as _);
            }
            self.look.sharpened(&[]);
            self.level = self.good;
            self.rough = 0.0;
        }
        if self.looks == 0 || rested < Self::RESTED {
            return None;
        }
        self.looks -= 1;
        // The coarser it is wanted, the more a place can be off without that.
        let places = seen.left_out((5.0 + (self.good - 19.0) * 0.45).max(4.0));
        if places == 0 {
            self.looks = 0;
            return None;
        }
        self.found += 1;
        Some(if places > Self::PLACES {
            self.good as _
        } else {
            Self::MENDING
        })
    }

    /// Has the next bands that need it prepared, as many as there is room for. Returns whether there
    /// are any.
    fn sharpen(&mut self, room: Option<Room>, seen: &mut impl Seen) -> bool {
        // What is as sharp as it is wanted is off by that much too.
        let need = seen.need(1.0 + (self.good - 19.0).max(0.0) * 0.1);
        if need.is_empty() {
            seen.bands(&[]);
            self.look.sharpened(&[]);
            self.level = self.good;
            self.rough = 0.0;
            return true;
        }
        // What comes in the meantime must not have to wait for long.
        let may = room.map_or(f32::MAX, |room| Self::WAITING * room.rate - room.owed);
        let price = 10.0 * (1.0 - (self.good - 19.0) * 0.022) * self.dear;
        self.done.resize(need.len(), 0);
        let all = need.iter().sum::<f32>().max(1.0);
        let (mut taken, mut bands) = (0.0, vec![false; need.len()]);
        // Those that have not had their turn come first.
        for turn in 0..Self::OFTEN {
            for (i, need) in need.iter().enumerate() {
                if need * price < Self::LITTLE || self.done[i] != turn || bands[i] {
                    continue;
                }
                // At least one, even if it is more than that.
                if taken > 0.0 && (taken + need) * price > may {
                    break;
                }
                taken += need;
                bands[i] = true;
                self.done[i] += 1;
            }
            if taken > 0.0 {
                break;
            }
        }
        if taken == 0.0 {
            return false;
        }
        seen.bands(&bands);
        self.look.sharpened(&bands);
        self.planned = taken * price;
        self.rough *= (1.0 - taken / all).max(0.0);
        true
    }

    /// Whether the next picture is to mend something as well. An encoder passes quickly over what has
    /// not changed, and thin lines that a coarse picture has lost would be missing for good.
    pub fn mends(&self) -> bool {
        self.mends
    }

    /// Whether a good part of the screen has shown a film for so long.
    pub fn filming(&mut self, long: Duration, now: Instant) -> bool {
        // A few pictures of another kind in between do not count.
        if self.filming.map_or(false, |f| f.1 + Self::CLOSE * 3 < now) {
            self.filming = None;
        }
        self.filming.map_or(false, |f| f.0 + long < now)
    }

    /// Whether the screen shows something that is still coarser than it is wanted.
    pub fn coarse(&self) -> bool {
        self.level > self.good || self.soft()
    }

    /// The picture is made and has so many bytes.
    pub fn made(&mut self, bytes: usize) {
        if bytes == 0 {
            return;
        }
        if self.planned > 0.0 {
            let really = ((bytes as f32 - Self::LEAST) / self.planned).clamp(0.4, 2.5);
            self.dear = (self.dear * really.powf(0.7)).clamp(0.7, 2.5);
            self.planned = 0.0;
        }
        if self.movement {
            self.debt += bytes as f32;
        }
        let bytes = (bytes as f32 - Self::LEAST - self.extra).max(0.0);
        let bytes = if self.soften { bytes * Self::SOFTER } else { bytes };
        match self.kind {
            Kind::Page(worth) if worth > 10_000.0 && !self.soften => {
                let really = bytes / worth / at(&PRICES, self.level);
                let trust = &mut self.trust[self.movement as usize];
                if self.movement {
                    *trust = (*trust + (really - *trust) * 0.3).clamp(0.5, 2.0);
                } else if worth > 25_000.0 && really > 0.6 {
                    // A picture without letters says nothing about pages, and neither does one page
                    // that fades into another: that looks new, but it is not.
                    *trust = (*trust + (really - *trust) * 0.3).clamp(0.8, 1.5);
                }
            }
            Kind::Film(worth) if worth > 1000.0 => {
                let level = if self.soften { Self::COARSEST } else { self.level };
                let really = bytes / worth * 2f32.powf((level - Self::MIDDLE) / Self::TWICE);
                self.film += (really.min(3.0) - self.film) * 0.4;
            }
            _ => {}
        }
    }

    fn trust(&self) -> f32 {
        self.trust[self.movement as usize]
    }

    /// How many bytes the picture is going to have at a step.
    fn expected(&self, step: f32) -> f32 {
        let cleared = self.cleared * self.trust() * at(&PRICES, step);
        let new = match self.kind {
            Kind::Page(worth) => worth * self.trust() * at(&PRICES, step),
            Kind::Film(worth) => {
                let part = self.film * 2f32.powf((Self::MIDDLE - step) / Self::TWICE);
                return Self::LEAST + worth * part + cleared;
            }
            Kind::Same => 0.0,
        };
        Self::LEAST + new + cleared + self.sharper(step)
    }

    /// How many of them are for what was coarse until now and gets sharper along with it.
    fn sharper(&self, step: f32) -> f32 {
        if step >= self.level {
            return 0.0;
        }
        let page = at(&SHARPER, step);
        self.rough * self.trust() * (page - at(&SPARED, self.level)).max(page * 0.3)
    }

    /// The finest step with which the picture is not bigger than that.
    fn finest(&self, bytes: f32) -> f32 {
        let mut step = self.good;
        while step < Self::COARSEST && self.expected(step) > bytes {
            step += 1.0;
        }
        step
    }

    fn take(&mut self, step: f32, worth: f32) -> u32 {
        let film = matches!(self.kind, Kind::Film(_));
        self.extra = if film { 0.0 } else { self.sharper(step) };
        self.extra += self.cleared * self.trust() * at(&PRICES, step);
        let rest = if self.coarse() { self.rough } else { 0.0 };
        self.rough = if step <= self.good {
            0.0
        } else if film {
            rest.max(worth) // it is the same place again and again
        } else {
            (rest + worth).min(rest.max(self.whole))
        };
        self.mends = step < self.level || self.cleared > 0.0;
        // Something new that is coarser makes no difference to the rest.
        self.level = if worth > 0.0 { step } else { step.min(self.level) };
        step.round() as _
    }
}
''',
    "src/zy_smooth.rs": r'''//! Keeps the remote picture moving evenly.
//!
//! Most screens are redrawn every 16.7 ms. A program that needs only a little longer than that for
//! one picture, or sleeps a little longer than it meant to, misses every second redraw and shows
//! 30 pictures a second instead of 60, whatever was asked for. This file holds what keeps the
//! controlled computer within that time:
//!
//! - `Session`: waits of a few milliseconds really take a few milliseconds, and Wi-Fi makes no
//!   breaks to look for other networks;
//! - `Pace`: the next picture is taken by appointment, so that small delays do not add up;
//! - `Share`: twice the pictures do not mean twice the data;
//! - `Flow`: what is on its way to a viewer stays short, and shows what the line carries;
//! - `Line`: neither a single picture nor a movement gets more data than that;
//! - `Meter`: how long each step takes, for the log and for the next point;
//! - `judge`: whether H264 is to be used because H265 is too slow on this computer;
//! - `too_slow`, `rested`: when the graphics chip takes over from the processor, and back.
//!
//! The other half is in libs/scrap/src/dxgi/mod.rs: a picture lent by Windows is copied and given
//! back at once.
//!
//! And for the computer that controls it:
//!
//! - `Play`: the pictures of a movement are shown at the pace at which they were taken;
//! - `Waiting`, `Chain`: what is done when more pictures wait than there is room for, or when one
//!   cannot be decoded, so that the stream goes on with the next complete picture.

use crate::zy_sharp::Room;
use base::message_proto::{video_frame, VideoFrame};
use hbb_common::{log, protobuf::Message as _};
use scrap::CodecFormat;
use std::{
    cell::Cell,
    collections::VecDeque,
    marker::PhantomData,
    sync::Mutex,
    time::{Duration, Instant},
};

/// While one of these lives, short waits are short.
///
/// Windows otherwise ends every wait with a tick of its clock, 15.6 ms apart: waiting 1 ms for the
/// graphics chip, or until the next packet is due, then costs almost a whole picture. Since Windows
/// 10 version 2004 each program has to ask for itself, and since Windows 11 a program without a
/// visible window also has to say that it means it.
///
/// Wi-Fi is told as well that nothing may be interrupted: Windows otherwise looks for other networks
/// now and then, and for some hundred milliseconds nothing gets through.
pub struct Session(());

static SESSIONS: Mutex<usize> = Mutex::new(0);

impl Session {
    pub fn begin() -> Self {
        let mut n = SESSIONS.lock().unwrap();
        *n += 1;
        if *n == 1 {
            os::short_waits(true);
            os::steady_radio();
        }
        Self(())
    }
}

impl Drop for Session {
    fn drop(&mut self) {
        let mut n = SESSIONS.lock().unwrap();
        *n = n.saturating_sub(1);
        if *n == 0 {
            os::short_waits(false);
            os::steady_radio();
        }
    }
}

/// While this lives, the thread that made it runs ahead of ordinary programs, so that a busy
/// computer can still be controlled. It has to be dropped by the same thread.
pub struct Ahead(PhantomData<*const ()>);

impl Ahead {
    pub fn begin() -> Self {
        os::ahead(true);
        Self(PhantomData)
    }
}

impl Drop for Ahead {
    fn drop(&mut self) {
        os::ahead(false);
    }
}

#[cfg(windows)]
mod os {
    use hbb_common::log;
    use std::{ffi::c_void, mem, ptr, sync::Mutex};
    use winapi::um::{
        libloaderapi::{GetProcAddress, LoadLibraryExW, LOAD_LIBRARY_SEARCH_SYSTEM32},
        processthreadsapi::{GetCurrentProcess, GetCurrentThread, SetThreadPriority},
        winbase::{THREAD_PRIORITY_ABOVE_NORMAL, THREAD_PRIORITY_NORMAL},
    };

    // ProcessPowerThrottling and its values, as in processthreadsapi.h
    const POWER_THROTTLING: i32 = 4;
    const EXECUTION_SPEED: u32 = 0x1;
    const IGNORE_TIMER_RESOLUTION: u32 = 0x4;

    #[repr(C)]
    struct PowerThrottling {
        version: u32,
        control: u32,
        state: u32,
    }

    /// A function of a Windows library, or None where this Windows does not have it.
    fn find(library: &str, name: &[u8]) -> Option<*const c_void> {
        debug_assert!(name.ends_with(b"\0"));
        let library: Vec<u16> = library.encode_utf16().chain(Some(0)).collect();
        unsafe {
            let library =
                LoadLibraryExW(library.as_ptr(), ptr::null_mut(), LOAD_LIBRARY_SEARCH_SYSTEM32);
            if library.is_null() {
                return None;
            }
            let f = GetProcAddress(library, name.as_ptr() as _) as *const c_void;
            (!f.is_null()).then_some(f)
        }
    }

    pub fn short_waits(on: bool) {
        type Period = unsafe extern "system" fn(u32) -> u32;
        let name: &[u8] = if on { b"timeBeginPeriod\0" } else { b"timeEndPeriod\0" };
        if let Some(f) = find("winmm.dll", name) {
            let f: Period = unsafe { mem::transmute(f) };
            unsafe { f(1) };
        }
        // Not to be slowed down to save power either. The timer part exists since Windows 11; an
        // older one refuses the whole request, so the rest is then asked for alone.
        type Set = unsafe extern "system" fn(*mut c_void, i32, *const c_void, u32) -> i32;
        if let Some(f) = find("kernel32.dll", b"SetProcessInformation\0") {
            let f: Set = unsafe { mem::transmute(f) };
            for control in [EXECUTION_SPEED | IGNORE_TIMER_RESOLUTION, EXECUTION_SPEED] {
                let request = PowerThrottling {
                    version: 1,
                    control: if on { control } else { 0 },
                    state: 0,
                };
                let done = unsafe {
                    f(
                        GetCurrentProcess() as _,
                        POWER_THROTTLING,
                        &request as *const _ as _,
                        mem::size_of::<PowerThrottling>() as _,
                    )
                };
                if done != 0 {
                    break;
                }
            }
        }
    }

    // The parts of wlanapi.h that are needed here.
    const CONNECTED: u32 = 1; // wlan_interface_state_connected
    const MEDIA_STREAMING_MODE: u32 = 3; // wlan_intf_opcode_media_streaming_mode

    #[repr(C)]
    struct Radio {
        id: [u32; 4],
        name: [u16; 256],
        state: u32,
    }

    #[repr(C)]
    struct Radios {
        count: u32,
        index: u32,
        first: [Radio; 1],
    }

    /// Has Wi-Fi stay on its channel as long as there is a session. A Windows service has to answer
    /// for that, so nobody waits for it. The mode ends with the handle, by itself if need be.
    pub fn steady_radio() {
        std::thread::spawn(|| {
            static HANDLE: Mutex<usize> = Mutex::new(0);
            let mut handle = HANDLE.lock().unwrap();
            let wanted = *super::SESSIONS.lock().unwrap() > 0;
            if wanted && *handle == 0 {
                *handle = unsafe { radio::open() }.unwrap_or(0);
            } else if !wanted && *handle != 0 {
                unsafe { radio::close(*handle) };
                *handle = 0;
            }
        });
    }

    mod radio {
        use super::*;

        type Open = unsafe extern "system" fn(u32, *mut c_void, *mut u32, *mut usize) -> u32;
        type Close = unsafe extern "system" fn(usize, *mut c_void) -> u32;
        type List = unsafe extern "system" fn(usize, *mut c_void, *mut *mut Radios) -> u32;
        type Set = unsafe extern "system" fn(
            usize,
            *const [u32; 4],
            u32,
            u32,
            *const c_void,
            *mut c_void,
        ) -> u32;
        type Free = unsafe extern "system" fn(*mut c_void);

        const LIBRARY: &str = "wlanapi.dll"; // not there on every Windows Server

        pub unsafe fn open() -> Option<usize> {
            let open: Open = mem::transmute(find(LIBRARY, b"WlanOpenHandle\0")?);
            let list: List = mem::transmute(find(LIBRARY, b"WlanEnumInterfaces\0")?);
            let set: Set = mem::transmute(find(LIBRARY, b"WlanSetInterface\0")?);
            let free: Free = mem::transmute(find(LIBRARY, b"WlanFreeMemory\0")?);
            let (mut version, mut handle) = (0, 0);
            if open(2, ptr::null_mut(), &mut version, &mut handle) != 0 {
                return None;
            }
            let mut radios: *mut Radios = ptr::null_mut();
            let mut steady = 0;
            if list(handle, ptr::null_mut(), &mut radios) == 0 && !radios.is_null() {
                let first = ptr::addr_of!((*radios).first) as *const Radio;
                for i in 0..(*radios).count as usize {
                    let radio = first.add(i);
                    let on: i32 = 1;
                    if (*radio).state == CONNECTED
                        && set(
                            handle,
                            ptr::addr_of!((*radio).id),
                            MEDIA_STREAMING_MODE,
                            mem::size_of::<i32>() as _,
                            &on as *const _ as _,
                            ptr::null_mut(),
                        ) == 0
                    {
                        steady += 1;
                    }
                }
                free(radios as _);
            }
            if steady == 0 {
                close(handle);
                return None;
            }
            log::info!("smooth: Wi-Fi makes no breaks during the session");
            Some(handle)
        }

        pub unsafe fn close(handle: usize) {
            if let Some(f) = find(LIBRARY, b"WlanCloseHandle\0") {
                let f: Close = mem::transmute(f);
                f(handle, ptr::null_mut());
            }
        }
    }

    pub fn ahead(on: bool) {
        let priority = if on {
            THREAD_PRIORITY_ABOVE_NORMAL
        } else {
            THREAD_PRIORITY_NORMAL
        };
        unsafe { SetThreadPriority(GetCurrentThread(), priority as _) };
    }
}

#[cfg(not(windows))]
mod os {
    pub fn short_waits(_on: bool) {}
    pub fn steady_radio() {}
    pub fn ahead(_on: bool) {}
}

/// When to take the next picture. Appointments follow each other in even steps; being late once
/// does not move the later ones, being late by a whole step or more starts anew.
#[derive(Default)]
pub struct Pace {
    due: Option<Instant>,
}

impl Pace {
    /// Sleeps until the next picture is due. `begun`: when work on the last one began.
    pub fn wait(&mut self, begun: Instant, step: Duration) {
        if let Some(pause) = self.pause(begun, step, Instant::now()) {
            std::thread::sleep(pause);
        }
    }

    fn pause(&mut self, begun: Instant, step: Duration, now: Instant) -> Option<Duration> {
        let due = self.due.unwrap_or(begun) + step;
        let late = now.saturating_duration_since(due);
        self.due = Some(if late >= step { now } else { due });
        (due > now).then(|| due - now)
    }
}

/// How much of the usual amount of data one picture may have.
///
/// A graphics chip is given a data rate and shares it out as if there were always 30 pictures a
/// second. At 60 it would send twice as much, which a line that is just wide enough turns into
/// delay. So during a movement with more than 30 pictures a second each one gets less, and the
/// full amount again as soon as the screen rests: that is when text is read.
pub struct Share {
    now: f32,
    changed: Option<Instant>,
    last: Option<Instant>,
    close: u32,
    gap: f32,
}

impl Default for Share {
    fn default() -> Self {
        Self {
            now: 1.0,
            changed: None,
            last: None,
            close: 0,
            gap: 0.0,
        }
    }
}

impl Share {
    const RATE: f32 = 30.0; // pictures a second a graphics chip reckons with
    const CLOSE: f32 = 60.0; // ms: pictures closer together than this belong to one movement
    const REST: Duration = Duration::from_millis(150);

    pub fn part(&self) -> f32 {
        self.now
    }

    /// A new picture went out.
    pub fn picture(&mut self, at: Instant) {
        let gap = self.last.replace(at).map(|last| ms(at.saturating_duration_since(last)));
        match gap {
            Some(gap) if gap < Self::CLOSE => {
                self.close += 1;
                // the average at first, later mostly the last ones
                self.gap += (gap - self.gap) * (1.0 / self.close as f32).max(0.12);
            }
            _ => {
                self.close = 0;
                self.set(1.0, at);
                return;
            }
        }
        if self.close < 4 {
            return;
        }
        let rate = 1000.0 / self.gap.max(1.0);
        // up to 36 a second is the usual rate with some unevenness
        let part = if rate < 36.0 { 1.0 } else { Self::RATE / rate };
        self.set(part.max(0.25), at);
    }

    /// The screen has not changed.
    pub fn still(&mut self, at: Instant) {
        if self
            .last
            .map_or(true, |last| at.saturating_duration_since(last) >= Self::REST)
        {
            self.close = 0;
            self.set(1.0, at);
        }
    }

    // Every change makes the encoder take a breath, so small ones are left out and the others are
    // kept apart. Less data is urgent, more is not, except when the screen rests anyway.
    fn set(&mut self, part: f32, at: Instant) {
        if (part - self.now).abs() < 0.08 {
            return;
        }
        let apart = if part < self.now {
            Duration::from_millis(200)
        } else if self.close == 0 {
            Duration::ZERO
        } else {
            Duration::from_millis(1000)
        };
        if self
            .changed
            .map_or(false, |changed| at.saturating_duration_since(changed) < apart)
        {
            return;
        }
        self.now = part;
        self.changed = Some(at);
    }
}

/// What is known of the way to the viewers.
#[derive(Debug, Default, Clone, Copy, PartialEq)]
pub struct Way {
    /// The longest round trip, in ms.
    pub far: Option<u32>,
    /// What the narrowest line carries, in bytes a millisecond, and how many ms something had to
    /// wait there lately; found out by `Flow`.
    pub carries: Option<f32>,
    pub late: f32,
    /// Over a long way: how quickly single big pictures got through, in bytes a millisecond. A lost
    /// packet can make that far too little, so it only counts for how big one may be.
    pub single: Option<f32>,
}

/// What `Flow` has found out about the line of one viewer, see `Way`.
#[derive(Debug, Default, Clone, Copy, PartialEq)]
pub struct Found {
    pub carries: Option<f32>,
    pub late: f32,
    pub single: Option<f32>,
}

impl Way {
    /// The longest way and the narrowest line. `screens`: how many share it.
    pub fn of(far: Option<u32>, lines: &[Found], screens: usize) -> Self {
        let part = 1.0 / screens.max(1) as f32;
        let least = |what: fn(&Found) -> Option<f32>| {
            lines.iter().filter_map(|l| what(l)).reduce(f32::min).map(|rate| rate * part)
        };
        Self {
            far,
            carries: least(|l| l.carries),
            late: lines.iter().fold(0.0, |most, l| l.late.max(most)),
            single: least(|l| l.single),
        }
    }
}

/// How much data the line gets.
///
/// Every byte of a picture has to arrive before anything of it is seen, and what comes after it has
/// to wait: the next pictures, the answer to a click. Left alone, encoders spend up to two seconds'
/// worth of data on the one picture in which the whole screen changes. That is half a megabyte,
/// where a page that scrolls needs ten or twenty kilobytes for each picture, and a line with 3 Mbit/s
/// is busy with it for more than a second. And at a high quality a movement as a whole needs more
/// than such a line carries, however small the single picture is. So
///
/// - one picture may keep the line busy for about a tenth of a second (res/zy_encoder.py for graphics
///   chips, vpxcodec.rs for the processor), and what it lacks in sharpness follows at once;
/// - during a movement the encoder makes a little less than the line carries, whatever quality is
///   set. The pictures are less sharp then, but there are as many as before, and they are not late;
/// - over a long way it takes a while until the line has answered, so after a big picture the next
///   one is not taken before most of it should be through.
///
/// Between computers of the same network everything arrives at once, and none of this is needed.
pub struct Line {
    way: Way,
    /// What the encoder makes if it may do as it likes, in bytes a millisecond.
    full: f32,
    least: u32,

    rate: f32, // bytes a millisecond the line is expected to carry
    owed: f32, // bytes it has not carried yet
    at: Instant,
    big: bool,    // whether the last picture is one that keeps it busy for a while
    sharpen: u32, // times the same picture still goes out quickly, sharper each time

    /// What the encoder really made during this movement, in bytes a millisecond, and since when.
    made: f32,
    last: Option<Instant>,
    moving: Duration,
    /// Some encoders make more than they are told to, and some lines carry more than they did.
    trim: f32,
    trimmed: Instant,
    part: f32,
    changed: Instant,
}

impl Line {
    const NEAR: u32 = 5; // ms: a round trip this short is one within the same network
    const PULL: f32 = 1.7; // times the data rate: what a line usually carries
    const WAITING: f32 = 60.0; // ms of that which may be waiting when the next picture is taken
    const MOST: f32 = 160.0; // ms: more is never reckoned with, the line may be faster than that
    const ROUGH: f32 = 60.0; // ms of the data rate: a picture this big had to be cut down
    const SHARPEN: u32 = 20;
    const BIG: usize = 40_000; // bytes

    const ONE: u32 = 125; // ms of the data rate one picture may have
    const LEAST: f32 = 80_000.0; // bytes it may have in any case: more than scrolling ever needs
    const LEAST_FAR: f32 = 30_000.0;
    const ROOM: f32 = 0.85; // of what the line carries
    const UNKNOWN: f32 = 625.0; // bytes a millisecond: what is taken for granted until it is known
    const NARROW: f32 = 800.0; // bytes a millisecond

    pub fn new(way: Way) -> Self {
        let now = Instant::now();
        let mut line = Self {
            way,
            full: 0.0,
            least: 0,
            rate: 0.0,
            owed: 0.0,
            at: now,
            big: false,
            sharpen: 0,
            made: 0.0,
            last: None,
            moving: Duration::ZERO,
            trim: 1.0,
            trimmed: now,
            part: 1.0,
            changed: now,
        };
        line.least = line.least();
        line
    }

    fn near(&self) -> bool {
        self.way.far.map_or(false, |far| far <= Self::NEAR)
    }

    fn short(&self) -> bool {
        self.way.far.map_or(false, |far| far <= Flow::SHORT.as_millis() as u32)
    }

    /// How quickly one picture gets through, as far as that is known.
    fn one(&self) -> Option<f32> {
        self.way.single.filter(|_| !self.short()).or(self.way.carries)
    }

    fn least(&self) -> u32 {
        let line = match self.one() {
            // The way there takes long enough. What a window that opens lacks in sharpness is there
            // a moment later, and that is sooner than the whole of it could have been.
            Some(carries) if !self.short() => {
                (carries * 140.0).clamp(Self::LEAST_FAR, Self::LEAST)
            }
            // 90 ms of the line; up to 210 ms where that would be too little for a page that scrolls
            Some(carries) => (carries * 90.0).max((carries * 210.0).min(Self::LEAST)),
            None => Self::LEAST,
        };
        let usual = self.full * self.part * Self::ONE as f32;
        line.max(usual).min(1_000_000.0) as _
    }

    /// For the encoder: how many bytes one picture may have. When it is opened the usual data rate
    /// is not known here yet, so it also gets the number of ms of that; 0 for no limit at all.
    pub fn one_picture(&self) -> (u32, u32) {
        (if self.near() { 0 } else { Self::ONE }, self.least)
    }

    /// The way and the data rate as they are now. Returns whether `one_picture` has changed.
    pub fn is(&mut self, way: Way, kbps: u32) -> bool {
        self.settle(Instant::now());
        let before = self.near();
        self.way = way;
        self.rate = self.one().unwrap_or(kbps as f32 / 8.0 * Self::PULL);
        // The measurements vary by a third, and that is no reason to disturb the encoder.
        let (least, now) = (self.least(), self.least);
        let other = least > now / 2 * 3 || least < now / 3 * 2;
        if other {
            self.least = least;
        }
        before != self.near() || other
    }

    /// What the encoder makes if it may do as it likes.
    pub fn full(&mut self, kbps: f32) {
        self.full = kbps / 8.0;
    }

    /// What part of that it may make now.
    pub fn part(&mut self) -> f32 {
        self.part_at(Instant::now())
    }

    fn part_at(&mut self, now: Instant) -> f32 {
        let part = match self.way.carries {
            Some(carries) if self.full > 0.0 && !self.near() => {
                // Over a long way too much is noticed late, and then there is more to make good.
                let jam = if self.short() { 1.0 } else { (1.0 - self.way.late / 1000.0).max(0.3) };
                carries * Self::ROOM / self.full * self.trim * jam
            }
            _ => 1.0,
        }
        .clamp(0.05, 1.0);
        // Every change makes the encoder take a breath. Less data is urgent, more is not.
        let apart = Duration::from_millis(if part < self.part { 200 } else { 1000 });
        if (part / self.part - 1.0).abs() > 0.08 && now >= self.changed + apart
            || part == 1.0 && self.part > 0.9 && self.part != 1.0
        {
            self.part = part;
            self.changed = now;
        }
        self.part
    }

    /// For the log.
    pub fn describe(&self) -> String {
        format!(
            "round trip {} ms, line carries {:.0} kbit/s ({:.0} for one picture), encoder gets {:.2}",
            self.way.far.unwrap_or_default(),
            self.way.carries.unwrap_or_default() * 8.0,
            self.way.single.unwrap_or_default() * 8.0,
            self.part,
        )
    }

    fn settle(&mut self, now: Instant) {
        let carried = ms(now.saturating_duration_since(self.at)) * self.rate;
        self.owed = (self.owed - carried).max(0.0);
        self.at = now;
    }

    fn add(&mut self, bytes: usize, now: Instant) {
        self.settle(now);
        self.owed = (self.owed + bytes as f32).min(self.rate * Self::MOST);
    }

    /// A new picture went out.
    pub fn picture(&mut self, bytes: usize, now: Instant) {
        self.add(bytes, now);
        self.big = bytes >= Self::BIG;
        let rough = bytes as f32 * Self::PULL > self.rate * Self::ROUGH;
        self.sharpen = if rough && !self.near() && self.rate > 0.0 {
            Self::SHARPEN
        } else {
            0
        };
        self.keep_to_it(bytes, now);
    }

    // Compares what the encoder really makes with what it may make.
    fn keep_to_it(&mut self, bytes: usize, now: Instant) {
        let gap = self.last.replace(now).map(|last| now.saturating_duration_since(last));
        let Some(gap) = gap.filter(|gap| *gap < Duration::from_millis(150)) else {
            // The first picture of a movement may be a big one, that says nothing about the others.
            self.moving = Duration::ZERO;
            self.made = 0.0;
            self.trim = self.trim.sqrt();
            return;
        };
        let gap_ms = ms(gap).max(0.1);
        self.moving += gap;
        // the average at first, later mostly the last 300 ms
        let weight = gap_ms / ms(self.moving).clamp(0.1, 300.0);
        self.made += (bytes as f32 / gap_ms - self.made) * weight.min(1.0);
        let Some(carries) = self.way.carries else {
            self.trim = 1.0;
            return;
        };
        // What was changed last has to show first: over a long way that takes longer.
        let settled = Duration::from_millis(300 + self.way.far.unwrap_or_default() as u64);
        if self.moving < settled || now < self.trimmed + settled {
            return;
        }
        let late = self.way.late;
        if !self.short() {
            // `Flow` finds out by itself when there is room for more.
            if late > Flow::LATE && self.made > carries * 0.6 {
                self.trim = (self.trim * 0.85).max(0.5);
            } else {
                self.trim = (self.trim * 1.1).min(1.0);
            }
            self.trimmed = now;
        } else if late > 35.0 && self.made > carries || late > 60.0 && self.made > carries * 0.8 {
            self.trim = (self.trim * (carries * Self::ROOM / self.made).clamp(0.7, 0.9)).max(0.3);
            self.trimmed = now;
        } else if late < 35.0 && self.part < 1.0 {
            // Next to nothing has to wait, so there is room for more.
            self.trim = (self.trim * 1.1).min(2.0);
            self.trimmed = now;
        }
    }

    /// The screen rests, and the same picture went out once more.
    pub fn again(&mut self, bytes: usize, now: Instant) {
        self.add(bytes, now);
        self.sharpen = self.sharpen.saturating_sub(1);
    }

    /// What there is room for, if the next picture can be made exactly as big as that; `None` close
    /// by, where it does not matter. See zy_sharp.rs.
    pub fn room(&mut self, now: Instant) -> Option<Room> {
        if self.near() {
            return None;
        }
        self.settle(now);
        let rate = self.one().unwrap_or(Self::UNKNOWN);
        // Something had to wait although the line should have been free: it carries less than that.
        let late = (1.0 - (self.way.late - 40.0) / 300.0).clamp(0.4, 1.0);
        // For the same quality a graphics chip gets half as much again.
        let wanted = self.full * 1.5;
        Some(Room {
            rate: rate * late,
            steady: self.way.carries.map_or(wanted, |c| wanted.min(c * Self::ROOM * late)),
            owed: self.owed,
            one: if self.short() { 120.0 } else { 140.0 },
        })
    }

    /// Whether the line carries less than a graphics chip needs for a sharp picture.
    pub fn narrow(&self) -> bool {
        self.way.carries.map_or(false, |carries| carries < Self::NARROW)
    }

    /// The same, and also while nothing is known of a line that is not a short one: lines that go
    /// a long way, or through a relay, are narrow far more often than not, and what a graphics
    /// chip makes too much there cannot be taken back (see `too_slow`).
    pub fn tight(&self) -> bool {
        self.narrow() || self.way.carries.is_none() && !self.short()
    }

    /// Whether the last picture is still being made sharp.
    pub fn sharpening(&self) -> bool {
        self.sharpen > 0
    }

    /// Whether there is room for a picture that nobody waits for.
    pub fn idle(&mut self, now: Instant) -> bool {
        self.settle(now);
        self.near() || self.owed <= self.rate * 10.0
    }

    /// Sleeps until there is room for the next picture, where `Flow` cannot see to that.
    pub fn wait(&mut self) {
        if let Some(pause) = self.pause(Instant::now()) {
            std::thread::sleep(pause);
        }
    }

    fn pause(&mut self, now: Instant) -> Option<Duration> {
        self.settle(now);
        let over = self.owed - self.rate * Self::WAITING;
        (self.big && !self.short() && over > 0.0)
            .then(|| Duration::from_secs_f32(over / self.rate / 1000.0))
    }
}

thread_local! {
    static BYTES: Cell<usize> = Cell::new(0);
}

/// Notes the size of a picture that goes out; `noted` gives what has come together since the last time.
pub fn note(picture: &VideoFrame) {
    BYTES.with(|b| b.set(b.get() + picture.compute_size() as usize));
}

pub fn noted() -> usize {
    BYTES.with(|b| b.take())
}

/// How long the steps of a picture take.
pub struct Meter {
    since: Instant,
    reports: u32,
    last: Option<Instant>,
    pictures: u32,
    moving: Duration,
    steps: u32,
    get: Duration,
    work: Duration,
    most: Duration,
    hand: Duration,
    bytes: usize,
    biggest: usize,
    recent: VecDeque<f32>,
    fresh: usize,
}

impl Default for Meter {
    fn default() -> Self {
        Self {
            since: Instant::now(),
            reports: 0,
            last: None,
            pictures: 0,
            moving: Duration::ZERO,
            steps: 0,
            get: Duration::ZERO,
            work: Duration::ZERO,
            most: Duration::ZERO,
            hand: Duration::ZERO,
            bytes: 0,
            biggest: 0,
            recent: VecDeque::new(),
            fresh: 0,
        }
    }
}

impl Meter {
    const RECENT: usize = 48;

    /// One picture: when it was asked for, when it was there, when it was compressed.
    pub fn picture(&mut self, asked: Instant, got: Instant, done: Instant) {
        if let Some(last) = self.last.replace(done) {
            let gap = done.saturating_duration_since(last);
            if gap < Duration::from_millis(100) {
                self.moving += gap;
                self.steps += 1;
            }
        }
        let work = done.saturating_duration_since(got);
        self.pictures += 1;
        self.get += got.saturating_duration_since(asked);
        self.work += work;
        self.most = self.most.max(work);
        if self.recent.len() == Self::RECENT {
            self.recent.pop_front();
        }
        self.recent.push_back(ms(work));
        self.fresh += 1;
    }

    /// Something rare was going on, so the last picture tells nothing about the usual time.
    pub fn unusual(&mut self) {
        self.recent.pop_back();
        self.fresh = self.fresh.saturating_sub(1);
    }

    /// How big the picture was.
    pub fn size(&mut self, bytes: usize) {
        self.bytes += bytes;
        self.biggest = self.biggest.max(bytes);
    }

    /// How long it took until the connections had the picture.
    pub fn handed(&mut self, time: Duration) {
        self.hand += time;
    }

    /// The usual time for compressing one picture, in ms: known after 48 pictures, then again
    /// after every 16.
    pub fn usual_work(&mut self) -> Option<f32> {
        if self.recent.len() < Self::RECENT || self.fresh < 16 {
            return None;
        }
        self.fresh = 0;
        let mut all: Vec<f32> = self.recent.iter().copied().collect();
        all.sort_by(|a, b| a.total_cmp(b));
        Some(all[all.len() / 2])
    }

    /// A line in the log now and then while the picture moves: every ten seconds in the first
    /// minute, then once a minute.
    pub fn report(&mut self, wanted: u32, how: impl FnOnce() -> String) {
        let every = Duration::from_secs(if self.reports < 6 { 10 } else { 60 });
        if self.since.elapsed() < every {
            return;
        }
        if let Some(line) = self.line(wanted) {
            log::info!("smooth: {line}, {}", how());
            self.reports += 1;
        }
        *self = Self {
            reports: self.reports,
            last: self.last,
            recent: std::mem::take(&mut self.recent),
            fresh: self.fresh,
            ..Default::default()
        };
    }

    fn line(&self, wanted: u32) -> Option<String> {
        if self.steps < 30 {
            return None;
        }
        let each = |sum: Duration| ms(sum) / self.pictures.max(1) as f32;
        Some(format!(
            "{:.1} of {wanted} pictures a second while moving; ms for one: get {:.1}, compress {:.1} (most {:.1}), hand on {:.1}; kB: {:.1} (most {:.0})",
            self.steps as f32 * 1000.0 / ms(self.moving).max(1.0),
            each(self.get),
            each(self.work),
            ms(self.most),
            each(self.hand),
            self.bytes as f32 / 1000.0 / self.pictures.max(1) as f32,
            self.biggest as f32 / 1000.0,
        ))
    }
}

/// H265 needs fewer bytes than H264, but some graphics chips (older ones from Intel above all) are
/// so slow with it that the picture stutters. Which one is right for this computer is found out by
/// trying, once: when H265 turns out to be too slow for the frame rate, H264 is used, and H265
/// again if that was no faster. Only where the choice is left to the program ("Auto").
#[derive(Debug, Clone, Copy, PartialEq)]
enum Judge {
    Open,
    Trying(f32), // H264, while H265 took this many ms
    Settled,
}

static JUDGE: Mutex<Judge> = Mutex::new(Judge::Open);

/// `work`: the usual time for one picture with `codec` on the graphics chip, in ms.
/// Returns whether H265 is to count as too slow, when that has changed.
pub fn judge(codec: CodecFormat, wanted: u32, work: f32) -> Option<bool> {
    let mut judge = JUDGE.lock().unwrap();
    let (next, slow) = judge.next(codec, wanted, work);
    if next != *judge {
        log::info!("smooth: {codec:?} takes {work:.1} ms for one picture: {next:?}");
        *judge = next;
    }
    slow
}

/// AV1 on the processor comes first, because windows and text take a fraction of the data with it
/// (zy_sharp.rs). But a film that fills the screen can be too much for the processor, and where the
/// line has room for it there is no reason to keep it so busy. Then the graphics chip takes over. As
/// soon as the screen rests AV1 is back, when nobody notices the change; if it turns out to be too
/// slow again and again, that takes longer every time.
///
/// Not over a tight line (`Line::tight`), though. A graphics chip cannot make a picture of a page
/// that scrolls as small as it is told to: measured with an Intel chip and H264, 5 to 11 kB each at
/// the lowest quality, where AV1 needs 1 to 3 for a sharp one. Forty or fifty of them a second are
/// more than such a line carries, so they pile up on the way, and all of them are blurred. There
/// AV1 stays, with as many pictures a second as the processor manages, and if the chip has the turn
/// when the line turns out to be tight, AV1 is back at once.
struct Turn {
    /// Since when the graphics chip has its turn, and how often it came to that.
    since: Option<Instant>,
    times: u32,
    /// Since when AV1 has been back.
    back: Option<Instant>,
    /// When AV1 came back because the line was tight.
    tight: Option<Instant>,
}

static TURN: Mutex<Turn> = Mutex::new(Turn { since: None, times: 0, back: None, tight: None });

/// `work`: the usual time for one picture with AV1, in ms. `tight`: see `Line::tight`. Returns
/// whether it is too long.
pub fn too_slow(wanted: u32, work: f32, tight: bool) -> bool {
    TURN.lock().unwrap().too_slow(wanted, work, tight, Instant::now())
}

/// A film is shown, and the graphics chip can do that as well.
pub fn film() {
    TURN.lock().unwrap().film(Instant::now());
}

/// `still`: how long nothing has changed on the screen. `tight`: see `Line::tight`. Returns
/// whether AV1 is to be used again.
pub fn rested(still: Duration, tight: bool) -> bool {
    TURN.lock().unwrap().rested(still, tight, Instant::now())
}

impl Turn {
    const STILL: Duration = Duration::from_secs(1);
    const FIRST: Duration = Duration::from_secs(20);
    const LONGEST: Duration = Duration::from_secs(600);

    fn too_slow(&mut self, wanted: u32, work: f32, tight: bool, now: Instant) -> bool {
        let most = (1200.0 / wanted.max(1) as f32).min(30.0);
        if tight || work <= most || self.since.is_some() {
            return false;
        }
        // What is known of a line changes; not back and forth with it.
        if self.tight.map_or(false, |tight| now < tight + Self::FIRST) {
            return false;
        }
        // It was quick enough for a long time, so this is something else.
        if self.back.map_or(false, |back| back + Self::LONGEST < now) {
            self.times = 0;
        }
        self.since = Some(now);
        self.times += 1;
        log::info!("smooth: AV1 takes {work:.1} ms for one picture, the graphics chip takes over");
        true
    }

    fn film(&mut self, now: Instant) {
        if self.since.is_none() {
            self.since = Some(now);
            self.times = self.times.max(1);
            log::info!("smooth: a film, the graphics chip takes over");
        }
    }

    fn rested(&mut self, still: Duration, tight: bool, now: Instant) -> bool {
        let Some(since) = self.since else {
            return false;
        };
        if tight {
            log::info!("smooth: the line is tight, AV1 takes over again");
            self.tight = Some(now);
        } else {
            let wait = (Self::FIRST * 2u32.pow((self.times - 1).min(5))).min(Self::LONGEST);
            if still < Self::STILL || now < since + wait {
                return false;
            }
        }
        self.since = None;
        self.back = Some(now);
        true
    }
}

impl Judge {
    fn next(self, codec: CodecFormat, wanted: u32, work: f32) -> (Self, Option<bool>) {
        // the rest of the time is for taking the picture and for unevenness
        let budget = 0.8 * 1000.0 / wanted.max(1) as f32;
        match (self, codec) {
            (Judge::Open, CodecFormat::H265) if wanted > 40 && work > budget => {
                (Judge::Trying(work), Some(true))
            }
            (Judge::Trying(h265), CodecFormat::H264) => {
                (Judge::Settled, (work > h265 * 0.85).then_some(false))
            }
            _ => (self, None),
        }
    }
}

fn ms(time: Duration) -> f32 {
    time.as_secs_f32() * 1000.0
}

/// Watches over what is on its way to one viewer.
///
/// Between two computers data can pile up where nobody here can see it: in Windows, in the relay,
/// in a router. A picture that has to wait there for a second is a second old when it arrives, and
/// so is everything behind it. But everything arrives in the order in which it was sent. So a
/// question goes along with the pictures again and again, one that every version of the viewer sends
/// back at once, and the answers tell two things:
///
/// - As long as one takes much longer than usual, too much is on its way, and no further picture is
///   taken. There are fewer pictures then, but none of them is old.
/// - While something is waiting, the answers follow each other as quickly as the line carries what
///   was sent between the questions. So it is known how much that is, and `Line` can see to it that
///   nothing has to wait in the first place.
///
/// Over a long way the answers come too late to tell about the next picture, and a lost packet that
/// has to be sent again holds one back for a quarter of a second. There it is the second point that
/// counts, and a single late answer means nothing.
#[derive(Default)]
pub struct Flow {
    asked: VecDeque<Question>,
    number: i64,
    /// All bytes handed to the connection, and when the last picture was.
    bytes: u64,
    begun: Option<Instant>,
    handed: Option<Instant>,
    /// How long an answer takes when nothing is in its way, and when that was seen last.
    usual: Option<(Duration, Instant)>,
    quickest: Option<Duration>,
    /// Over a long way: the quickest answer of the last seconds, and of as many before.
    lately: Option<(Instant, Duration, Duration)>,
    /// And when the line was busy without a pause; since when it is, and what had been sent then.
    busy: Option<Instant>,
    jam: Option<(Instant, u64)>,
    /// The question that was sent when nothing else was on its way.
    alone: i64,
    /// The last answer: when it came, how much later than usual, and to which question.
    answer: Option<(Instant, Duration, Question)>,
    /// What the line carries, in bytes a millisecond.
    seen: VecDeque<f32>,
    carries: Option<f32>,
    single: Option<f32>,
    /// The last answers: when each came, how many ms later than usual, and to which question.
    late: VecDeque<(Instant, f32, Question)>,
    /// Since when nothing had to wait, and what was sent since then.
    easy: Option<(Instant, u64)>,
    /// The displays of which no picture is taken for now.
    held: Vec<usize>,
    /// Not before nothing is on its way any more, to see how long an answer takes then.
    emptying: bool,
}

#[derive(Clone, Copy)]
struct Question {
    number: i64,
    at: Instant,
    bytes: u64,
    handed: Option<Instant>,
}

impl Flow {
    /// A round trip up to this is a short way.
    pub const SHORT: Duration = Duration::from_millis(60);
    const EVERY: Duration = Duration::from_millis(40);
    /// How much longer than usual an answer may take.
    const MORE: Duration = Duration::from_millis(80);
    const MORE_FAR: Duration = Duration::from_millis(400);
    /// After this long without an answer there is no point in waiting for it.
    const LOST: Duration = Duration::from_millis(1500);
    /// This much later than usual still counts as usual, and it has to be seen this often.
    const ABOUT: Duration = Duration::from_millis(15);
    const RENEW: Duration = Duration::from_secs(5);
    /// A picture of so many bytes gets a question before and one after it.
    const BIG: usize = 20_000;
    const LATELY: Duration = Duration::from_millis(300);
    const LATELY_FAR: Duration = Duration::from_millis(200);
    /// Over a long way: what is late by less than this need not have waited behind something else.
    const LATE: f32 = 50.0; // ms
    /// Lost packets alone hardly ever make all answers late for so long.
    const LONG: Duration = Duration::from_secs(1);
    /// How long to go without a jam before it is tried whether the line carries more.
    const CALM: Duration = Duration::from_secs(10);
    const AT_ONCE: Duration = Duration::from_millis(2);

    /// Whether it is a short way. It stays one when others use the line as well and everything takes
    /// longer.
    fn short(&self) -> bool {
        self.quickest.map_or(false, |quickest| quickest <= Self::SHORT)
    }

    /// Whether too much is on its way.
    pub fn full(&self) -> bool {
        self.full_at(Instant::now())
    }

    fn full_at(&self, now: Instant) -> bool {
        let (Some((usual, _)), Some(oldest)) = (self.usual, self.asked.front()) else {
            return false;
        };
        let more = if self.short() { Self::MORE } else { Self::MORE_FAR };
        let waited = now.saturating_duration_since(oldest.at);
        waited < usual + Self::LOST && (self.emptying || waited > usual + more)
    }

    pub fn hold(&mut self, display: usize) {
        self.hold_at(display, Instant::now());
    }

    fn hold_at(&mut self, display: usize, now: Instant) {
        if !self.held.contains(&display) {
            self.held.push(display);
        }
        // What takes longer all the time may have become the usual thing, because others use the
        // line as well. That shows as soon as nothing of ours is on its way.
        self.emptying |= self.short() && self.usual.map_or(false, |u| u.1 + Self::RENEW < now);
    }

    /// Something else than a picture was handed to the connection.
    pub fn passed(&mut self, bytes: usize) {
        self.bytes += bytes as u64;
    }

    /// A picture is to be handed to the connection. Returns the question to send ahead of it, if
    /// there is one to ask.
    pub fn before(&mut self, bytes: usize) -> Option<i64> {
        self.before_at(bytes, Instant::now())
    }

    fn before_at(&mut self, bytes: usize, now: Instant) -> Option<i64> {
        self.begun = Some(now);
        // One that is never answered must not stand in the way of the others for ever.
        while self.asked.front().map_or(false, |a| a.at + Self::LOST * 4 < now) {
            self.asked.pop_front();
        }
        let renew = self.asked.is_empty() && self.usual.map_or(true, |u| u.1 + Self::RENEW < now);
        if renew {
            self.alone = self.number - 1;
        } else if bytes < Self::BIG
            || self.usual.is_none()
            || self.asked.back().map_or(false, |a| a.at + Self::AT_ONCE > now)
        {
            return None;
        }
        Some(self.ask(now))
    }

    /// It was handed over. Returns the question to send after it.
    pub fn after(&mut self, bytes: usize) -> Option<i64> {
        self.after_at(bytes, Instant::now())
    }

    fn after_at(&mut self, bytes: usize, now: Instant) -> Option<i64> {
        self.bytes += bytes as u64;
        self.handed = self.begun;
        let due = self.asked.back().map_or(true, |a| a.at + Self::EVERY <= now);
        (due || bytes >= Self::BIG).then(|| self.ask(now))
    }

    fn ask(&mut self, now: Instant) -> i64 {
        // Downwards, so that they cannot be taken for the questions of the original program.
        self.number -= 1;
        self.asked.push_back(Question {
            number: self.number,
            at: now,
            bytes: self.bytes,
            handed: self.handed,
        });
        self.number
    }

    /// The answer to question `number` is here. Returns the displays of which the next picture can
    /// be taken.
    pub fn answered(&mut self, number: i64) -> Vec<usize> {
        self.answered_at(number, Instant::now())
    }

    fn answered_at(&mut self, number: i64, now: Instant) -> Vec<usize> {
        while self.asked.front().map_or(false, |a| a.number >= number) {
            if let Some(question) = self.asked.pop_front() {
                if question.number == number {
                    self.learn(question, now);
                }
            }
        }
        if self.asked.is_empty() {
            self.emptying = false;
        }
        if self.full_at(now) {
            return Vec::new();
        }
        std::mem::take(&mut self.held)
    }

    fn learn(&mut self, question: Question, now: Instant) {
        let took = now.saturating_duration_since(question.at);
        self.quickest = Some(self.quickest.map_or(took, |q| q.min(took)));
        match self.usual {
            Some((usual, _)) if question.number != self.alone => {
                if took <= usual + Self::ABOUT {
                    self.usual = Some((usual.min(took), now));
                }
            }
            _ => self.usual = Some((took, now)),
        }
        if !self.short() {
            // Nothing is ever held back to see how long an answer takes on an empty line. But now
            // and then it is empty, so it is the quickest one of the last seconds.
            let (since, least, before) = self.lately.unwrap_or((now, took, took));
            let least = least.min(took);
            self.lately = Some(if since + Self::RENEW < now {
                (now, took, least)
            } else {
                (since, least, before)
            });
            self.usual = Some((least.min(before), now));
        }
        let usual = self.usual.map_or(took, |u| u.0);
        let late = took.saturating_sub(usual);
        self.late.push_back((now, ms(late), question));
        // On a narrow line with a long queue the answers come rarely.
        let lately = if self.short() { Self::LATELY } else { Self::LATELY_FAR };
        while self.late.len() > 4 && self.late.front().map_or(false, |l| l.0 + lately < now) {
            self.late.pop_front();
        }
        if !self.short() {
            self.learn_far(question, now);
            return;
        }
        if let Some((came, late, before)) = self.answer.replace((now, late, question)) {
            let bytes = question.bytes.saturating_sub(before.bytes);
            // What was sent between the two questions has to have been waiting when the first of
            // them was through. If there was a gap, the time tells nothing. And if the answers came
            // in the same rhythm as the questions, that was ours and not that of the line.
            let waiting = question
                .handed
                .map_or(false, |at| at <= before.at + late + Self::AT_ONCE);
            let asked = ms(question.at.saturating_duration_since(before.at));
            let time = ms(now.saturating_duration_since(came));
            let ours = (0.8..1.25).contains(&(time / asked.max(0.1)));
            self.unhindered(bytes, question.at);
            if bytes >= Self::BIG as u64 / 2 && waiting && !ours {
                self.sample(bytes as f32 / time.max(2.0));
                self.carries = self.middle();
            }
        }
    }

    fn sample(&mut self, rate: f32) {
        if self.seen.len() == 5 {
            self.seen.pop_front();
        }
        self.seen.push_back(rate);
    }

    fn middle(&self) -> Option<f32> {
        let mut sorted: Vec<f32> = self.seen.iter().cloned().collect();
        sorted.sort_by(|a, b| a.total_cmp(b));
        sorted.get(sorted.len() / 2).copied()
    }

    // Over a long way: as long as every answer is late the line is busy without a pause, and what
    // gets through then is what it carries.
    fn learn_far(&mut self, question: Question, now: Instant) {
        if let Some((came, _, before)) = self.answer.replace((now, Duration::ZERO, question)) {
            let bytes = question.bytes.saturating_sub(before.bytes);
            if bytes >= Self::BIG as u64 && question.at <= before.at + Self::AT_ONCE * 5 {
                let time = ms(now.saturating_duration_since(came));
                self.sample(bytes as f32 / time.max(2.0));
                self.single = self.middle();
                if self.carries.is_none() {
                    // To begin with; see `unhindered`.
                    self.carries = self.single.map(|single| single * 1.3);
                }
            }
        }
        let Some(&last) = self.late.iter().rev().nth(1) else {
            return;
        };
        self.unhindered(question.bytes.saturating_sub(last.2.bytes), question.at);
        if self.lateness() <= Self::LATE {
            self.jam = None;
            return;
        }
        let (since, sent) = *self.jam.get_or_insert((now, question.bytes));
        // After a lost packet everything behind it comes at once. So this is about how quickly most
        // of the bytes came, and not about how long they took altogether. And if the answers came in
        // the same rhythm as the questions, that was ours: then the way has only become longer.
        let mut steps: Vec<(f32, u64)> = (self.late.iter())
            .zip(self.late.iter().skip(1))
            .filter_map(|(a, b)| {
                let bytes = b.2.bytes.saturating_sub(a.2.bytes);
                let time = ms(b.0.saturating_duration_since(a.0)).max(0.5);
                let asked = ms(b.2.at.saturating_duration_since(a.2.at)).max(0.1);
                (!(0.8..1.25).contains(&(time / asked))).then(|| (bytes as f32 / time, bytes))
            })
            .collect();
        steps.sort_by(|a, b| a.0.total_cmp(&b.0));
        let half = steps.iter().map(|s| s.1).sum::<u64>() / 2;
        let mut sum = 0;
        let found = steps.iter().find(|s| {
            sum += s.1;
            sum > half
        });
        if let Some(&(mut through, _)) = found {
            // After a while the whole of it can be told as well, lost packets or not.
            let time = now.saturating_duration_since(since);
            if time >= Self::LONG {
                through = through.min(question.bytes.saturating_sub(sent) as f32 / ms(time));
            }
            self.carries = Some(match self.carries {
                // What came at once after a lost packet; a line that is jammed has no more room.
                Some(carries) if through > carries * 1.5 => carries,
                Some(carries) => carries + (through - carries) * 0.3,
                None => through,
            });
            self.busy = Some(now);
        }
    }

    // As long as nothing has to wait, a line carries at least what it is given. So that is how it
    // is noticed that it carries more than it did when it was measured.
    fn unhindered(&mut self, bytes: u64, asked: Instant) {
        let waited = self.lateness() > 35.0;
        let Some((since, sum)) = self.easy.filter(|_| !waited) else {
            self.easy = Some((asked, 0));
            return;
        };
        let (sum, time) = (sum + bytes, ms(asked.saturating_duration_since(since)));
        if time < 400.0 {
            self.easy = Some((since, sum));
            return;
        }
        self.easy = Some((asked, 0));
        let given = sum as f32 / time;
        let Some(carries) = self.carries else {
            return;
        };
        if given > carries {
            self.carries = Some(given);
            if self.short() {
                self.seen.clear();
                self.seen.push_back(given);
            }
        } else if !self.short() && given > carries * 0.6 {
            // It gives what it may, so the line may have room for more. That is found out little by
            // little, and not again soon after a jam: a jam is noticed late.
            if self.busy.map_or(true, |at| at + Self::CALM < asked) {
                self.carries = Some(carries * 1.06);
            }
        }
    }

    /// How many ms something had to wait lately. Over a long way that is the least that any answer
    /// says: behind something else all of them are late, after a lost packet only some.
    fn lateness(&self) -> f32 {
        if self.short() {
            return self.late.iter().fold(0.0, |most, l| l.1.max(most));
        }
        let (Some(first), Some(last)) = (self.late.front(), self.late.back()) else {
            return 0.0;
        };
        if self.late.len() < 4 || last.0.saturating_duration_since(first.0) < Self::LATELY_FAR / 2 {
            return 0.0;
        }
        self.late.iter().fold(f32::MAX, |least, l| l.1.min(least))
    }

    /// What is known of the line by now.
    pub fn found(&self) -> Found {
        Found {
            carries: self.carries,
            late: self.lateness(),
            single: self.single,
        }
    }

    /// The displays that have to go on although no answer came.
    pub fn overdue(&mut self) -> Option<Vec<usize>> {
        (!self.held.is_empty() && !self.full()).then(|| std::mem::take(&mut self.held))
    }
}

/// Shows the pictures of a movement at the pace at which they were taken.
///
/// A big picture takes longer on its way than a small one, and a radio link holds everything back
/// now and then. Shown as soon as they are there, the pictures of an even movement come unevenly,
/// and that looks as if it stopped and jumped although not one is missing. But each of them tells
/// when it was taken. So during a movement they are shown a little later than the quickest ones
/// could be, all by the same amount: as much as most of them need, and never more than `MOST`.
///
/// The first picture after a rest is always shown at once, because that is the one that answers a
/// click or a key; the delay then grows little by little.
#[derive(Default)]
pub struct Play {
    /// When a picture was ready, less when it was taken; the clocks of both computers do not matter
    /// because only the differences do. In ms, together with when that was.
    ways: VecDeque<(Instant, f64)>,
    /// How much later than the quickest the last pictures of movements were, in ms.
    late: VecDeque<f64>,
    begun: Option<Instant>,
    last: i64,
    /// How much later than the quickest pictures are shown now, and how much would be right.
    delay: f64,
    right: f64,
}

impl Play {
    const MOST: f64 = 25.0; // ms
    const GROWS: f64 = 4.0; // ms from picture to picture
    const REST: i64 = 60; // ms: pictures closer together than this belong to one movement
    const REMEMBER: Duration = Duration::from_secs(5);

    /// Sleeps until the picture taken at `taken` is to be shown. `waiting`: how many others are
    /// already there.
    pub fn wait(&mut self, taken: Option<i64>, waiting: usize) {
        let Some(taken) = taken else {
            return;
        };
        if let Some(pause) = self.pause(taken, waiting, Instant::now()) {
            std::thread::sleep(pause);
        }
    }

    pub fn pause(&mut self, taken: i64, waiting: usize, now: Instant) -> Option<Duration> {
        let begun = *self.begun.get_or_insert(now);
        if taken < self.last {
            // The other computer has begun anew.
            self.ways.clear();
            self.delay = 0.0;
        }
        let since = taken - self.last;
        self.last = taken;
        let way = now.saturating_duration_since(begun).as_secs_f64() * 1000.0 - taken as f64;
        self.ways.push_back((now, way));
        while self.ways.front().map_or(false, |w| w.0 + Self::REMEMBER < now) {
            self.ways.pop_front();
        }
        let quickest = self.ways.iter().fold(f64::MAX, |q, w| q.min(w.1));
        if !(1..Self::REST).contains(&since) {
            self.delay = 0.0;
            return None;
        }
        self.late.push_back(way - quickest);
        if self.late.len() > 100 {
            self.late.pop_front();
        }
        if self.late.len() >= 8 {
            let mut sorted: Vec<f64> = self.late.iter().cloned().collect();
            sorted.sort_by(|a, b| a.total_cmp(b));
            self.right = sorted[sorted.len() * 9 / 10].min(Self::MOST);
        }
        self.delay = if self.delay < self.right {
            (self.delay + Self::GROWS).min(self.right)
        } else {
            (self.delay - 0.2).max(self.right)
        };
        // With others waiting the pictures are late already.
        let pause = quickest + self.delay - way;
        (waiting <= 1 && pause > 0.5).then(|| Duration::from_secs_f64(pause / 1000.0))
    }
}

/// When a picture was taken, in ms by a clock of the other computer.
pub fn taken(picture: &VideoFrame) -> Option<i64> {
    use video_frame::Union::*;
    let frames = match picture.union.as_ref()? {
        Vp8s(f) | Vp9s(f) | Av1s(f) | H264s(f) | H265s(f) => f,
        _ => return None,
    };
    frames.frames.last().map(|f| f.pts)
}

/// Whether the picture can be decoded without any other ("key frame"): a stream begins with such
/// a one, and the other computer sends one whenever it is asked to.
pub fn complete(picture: &VideoFrame) -> bool {
    use video_frame::Union::*;
    match picture.union.as_ref() {
        Some(Vp8s(f) | Vp9s(f) | Av1s(f) | H264s(f) | H265s(f)) => f.frames.iter().any(|f| f.key),
        _ => false,
    }
}

/// What is done with a picture that has arrived, see `Waiting`.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Take {
    /// A complete one: it goes to the decoder by the direct way, and those after it can be
    /// used again.
    Complete,
    /// It joins the row.
    Wait,
    /// It is left out; `ask`: a complete one is to be asked for now.
    LeftOut { ask: bool },
}

/// The pictures that wait for the decoder.
///
/// Every picture but a complete one is made from the one before it, so the decoder needs them all
/// and in order. They wait for it in a row with room for a certain number. That is enough unless
/// they come faster than they can be decoded for seconds on end: 120 pictures a second were asked
/// for and the processor of the viewer decodes 80, or a line that stood still delivers everything
/// at once. When the row was full the oldest one used to be thrown away. The decoder then got
/// pictures that lacked the one before them, AV1 answers that with an error for each of them until
/// the next complete one, and after three errors the format was given up for as long as the window
/// stayed open: a graphics chip had to make the pictures from then on, several times as big, which
/// a narrow line does not carry.
///
/// So now the ones that wait are left as they are. The one that has no room is left out, and so is
/// every one after it until the next complete one, which is asked for at once and again every
/// second until it is there; never more often than that, so that a decoder which cannot keep up at
/// all is not sent one big picture after the other on top of it.
#[derive(Debug, Default)]
pub struct Waiting {
    /// Since when pictures are left out, how many, and when a complete one was asked for last.
    since: Option<Instant>,
    left_out: u32,
    asked: Option<Instant>,
}

impl Waiting {
    const ASK_AGAIN: Duration = Duration::from_secs(1);

    /// `complete`: see `complete`. `full`: there is no room in the row.
    pub fn take(&mut self, complete: bool, full: bool, now: Instant) -> Take {
        if complete {
            if let Some(since) = self.since.take() {
                log::info!(
                    "decoder: goes on with a complete picture after {} ms, {} were left out",
                    now.saturating_duration_since(since).as_millis(),
                    self.left_out
                );
            }
            self.left_out = 0;
            return Take::Complete;
        }
        if self.since.is_none() {
            if !full {
                return Take::Wait;
            }
            self.since = Some(now);
            log::info!("decoder: more pictures are waiting than there is room for, the next ones are left out until a complete one");
        }
        self.left_out += 1;
        let ask = self.asked.map_or(true, |asked| asked + Self::ASK_AGAIN <= now);
        if ask {
            self.asked = Some(now);
        }
        Take::LeftOut { ask }
    }
}

/// What the decoder gets, see `Chain`.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Next {
    Decode,
    /// The picture is of no use to it; `ask`: a complete one is to be asked for now.
    LeaveOut { ask: bool },
}

/// Keeps the decoder to pictures that it can make something of.
///
/// A decoder that is new, and one that could not decode a picture, can only go on with a complete
/// one; everything else fails, whatever the reason was the first time. Those failures used to be
/// counted, and three of them meant that the format was given up. Now the pictures in between are
/// left out and a complete one is asked for; only a complete picture that cannot be decoded says
/// that the decoder is of no use (`VideoHandler::handle_frame`). If pictures keep failing right
/// after complete ones, that says so too (`hopeless`).
#[derive(Debug, Default)]
pub struct Chain {
    /// Since when the decoder waits for a complete picture, how many were left out, and when one
    /// was asked for last.
    broken: Option<Instant>,
    left_out: u32,
    asked: Option<Instant>,
    /// When pictures could not be decoded lately.
    failed: VecDeque<Instant>,
}

impl Chain {
    const ASK_AGAIN: Duration = Duration::from_secs(1);
    const LATELY: Duration = Duration::from_secs(10);
    const HOPELESS: usize = 6;

    /// `complete`: see `complete`. `fresh`: the decoder for this picture is yet to be made, because
    /// it is the first one or of another format than the one before.
    pub fn next(&mut self, complete: bool, fresh: bool, now: Instant) -> Next {
        if complete {
            if let Some(since) = self.broken.take() {
                log::info!(
                    "decoder: goes on with a complete picture after {} ms, {} were left out",
                    now.saturating_duration_since(since).as_millis(),
                    self.left_out
                );
            }
            self.left_out = 0;
            self.asked = None;
            return Next::Decode;
        }
        if fresh && self.broken.is_none() {
            self.broken = Some(now);
            log::info!("decoder: a stream does not begin with a complete picture, waiting for one");
        }
        if self.broken.is_none() {
            return Next::Decode;
        }
        self.left_out += 1;
        Next::LeaveOut { ask: self.ask(now) }
    }

    /// The decoder could not decode a picture. Returns whether a complete one is to be asked for.
    pub fn failed(&mut self, now: Instant) -> bool {
        self.failed.push_back(now);
        while self.failed.front().map_or(false, |at| *at + Self::LATELY < now) {
            self.failed.pop_front();
        }
        if self.broken.is_none() {
            self.broken = Some(now);
            log::info!("decoder: a picture could not be decoded, the next ones are left out until a complete one");
        }
        self.ask(now)
    }

    /// The decoder was made anew without a picture being the reason.
    pub fn renewed(&mut self, now: Instant) {
        self.broken.get_or_insert(now);
    }

    /// Whether the decoder fails so often, complete pictures in between, that it is of no use.
    pub fn hopeless(&self) -> bool {
        self.failed.len() >= Self::HOPELESS
    }

    fn ask(&mut self, now: Instant) -> bool {
        let ask = self.asked.map_or(true, |asked| asked + Self::ASK_AGAIN <= now);
        if ask {
            self.asked = Some(now);
        }
        ask
    }
}
''',
    "res/zy_encoder.py": r'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZyDesk: makes the encoders of graphics chips faster, and big changes on the screen arrive sooner.

Called by build.py before the program is compiled. The library behind the hardware encoders
(hwcodec, a dependency that cargo downloads in the version Cargo.lock names) gives Intel's encoders
no advice about speed. They then work the thorough way, which on many laptops takes longer for one
picture than the screen shows it: 30 pictures a second at most, whatever is asked for.

After this change they are first asked for their "low power" way: it uses only the part of the chip
that is made for encoding and is several times faster. Older chips have it for H264 only; where it
is refused, the thorough way is used as before, but with the quickest preset.

It gives the encoders no advice about the size of a picture either. They then
spend up to two seconds' worth of the data rate on the one picture in which the whole screen
changes, and a narrow line needs a second for it. After this change one picture may have an eighth
of a second's worth, but always as many bytes as the program says, which is more than a page that
scrolls needs; no limit when the viewers are close by. See `Line` in src/zy_smooth.rs.

It changes the downloaded copy that is about to be compiled, nothing else. Every text to be replaced
has to be there exactly once, otherwise the build stops. Licence: as the library itself.
"""
import json
import os
import subprocess
import sys

MARK = "ZyDesk"

UTIL_H = "cpp/common/util.h"
UTIL = "cpp/common/util.cpp"
VRAM = "cpp/ffmpeg_vram/ffmpeg_vram_encode.cpp"
RAM = "cpp/ffmpeg_ram/ffmpeg_ram_encode.cpp"

CHANGES = [
    (UTIL_H, """bool set_others(void *priv_data, const std::string &name);
""", """bool set_others(void *priv_data, const std::string &name);
bool zy_is_intel(const std::string &name);
void zy_set_speed(void *priv_data, const std::string &name, bool low_power, bool limited);
void zy_limit_picture(AVCodecContext *c, const std::string &name, int kbs);
"""),
    (UTIL, """namespace util_encode {

void set_av_codec_ctx(AVCodecContext *c, const std::string &name, int kbs,
""", """#include <algorithm>
#include <atomic>

// ZyDesk: how many bytes one picture may have. The program sets it; an encoder takes it over when it
// is opened or its data rate is set. The program does not know the data rate before that, so when it
// is opened there is also a number of milliseconds of it; 0 for no limit at all.
static std::atomic<int> zy_ms(125), zy_least(80000);

extern "C" void zy_one_picture(int ms, int least) {
  zy_ms = ms;
  zy_least = least;
}

namespace util_encode {

void set_av_codec_ctx(AVCodecContext *c, const std::string &name, int kbs,
"""),
    (UTIL, """    c->profile = FF_PROFILE_HEVC_MAIN;
  }
}
""", """    c->profile = FF_PROFILE_HEVC_MAIN;
  }
  zy_limit_picture(c, name, kbs);
}
"""),
    (UTIL, """      c->rc_max_rate = c->bit_rate;
    }
  }
  return true;
}
""", """      c->rc_max_rate = c->bit_rate;
    }
    zy_limit_picture(c, name, kbs);
  }
  return true;
}
"""),
    (UTIL, """bool change_bit_rate(AVCodecContext *c, const std::string &name, int kbs) {
""", """bool zy_is_intel(const std::string &name) {
  return name.find("_qsv") != std::string::npos;
}

// ZyDesk: "low power" uses only the part of an Intel chip that is made for encoding. The other way
// also needs its 3D part and takes several times as long, so it gets the quickest preset. H265 gets
// that in any case: some drivers accept "low power" for it without having it.
void zy_set_speed(void *priv_data, const std::string &name, bool low_power, bool limited) {
  int ret;
  if (!zy_is_intel(name))
    return;
  if (!limited && (ret = av_opt_set_int(priv_data, "max_frame_size", -1, 0)) < 0) {
    LOG_ERROR(std::string("qsv set max_frame_size failed, ret = ") + av_err2str(ret));
  }
  if (low_power && (ret = av_opt_set_int(priv_data, "low_power", 1, 0)) < 0) {
    LOG_ERROR(std::string("qsv set low_power failed, ret = ") + av_err2str(ret));
  }
  if ((!low_power || name.find("hevc") != std::string::npos) &&
      (ret = av_opt_set(priv_data, "preset", "veryfast", 0)) < 0) {
    LOG_ERROR(std::string("qsv set preset failed, ret = ") + av_err2str(ret));
  }
}

// ZyDesk: see the top of this file.
void zy_limit_picture(AVCodecContext *c, const std::string &name, int kbs) {
  if (kbs <= 0)
    return;
  const int ms = zy_ms;
  int bytes = ms > 0 ? (int)zy_least : 0;
  if (!avcodec_is_open(c))
    bytes = (std::max)(kbs / 8 * ms, bytes);
  if (name.find("nvenc") != std::string::npos) {
    // What may come at once, in bits: a movement lives on it too, not only one picture. Without a
    // limit as much as FFmpeg gives by itself.
    c->rc_buffer_size = ms > 0 ? (std::min)(bytes * 12, kbs * 2000) : kbs * 2000;
  } else if (zy_is_intel(name)) {
    // Not its data buffer: that one cannot be changed while the encoder runs.
    int64_t now = -1;
    int ret;
    if (avcodec_is_open(c) &&
        (av_opt_get_int(c->priv_data, "max_frame_size", 0, &now) < 0 || now < 0))
      return; // It was opened without, because the chip did not want it.
    if ((ret = av_opt_set_int(c->priv_data, "max_frame_size",
                              ms > 0 ? bytes : 8 << 20, 0)) < 0) {
      LOG_ERROR(std::string("qsv set max_frame_size failed, ret = ") + av_err2str(ret));
    }
  } else if (name.find("_amf") != std::string::npos && ms > 0 && !avcodec_is_open(c)) {
    // AMD's cannot be told later, so it stays the same for every line. In bits.
    const int64_t bits = (int64_t)(std::max)(bytes, 100000) * 8;
    int ret;
    if ((ret = av_opt_set_int(c->priv_data, "max_au_size", bits, 0)) < 0) {
      LOG_ERROR(std::string("amf set max_au_size failed, ret = ") + av_err2str(ret));
    }
  }
}

bool change_bit_rate(AVCodecContext *c, const std::string &name, int kbs) {
"""),
    (VRAM, """  int32_t gop_;

  const int align_ = 0;
""", """  int32_t gop_;
  bool low_power_ = true; // ZyDesk: see util_encode::zy_set_speed
  bool limited_ = true;

  const int align_ = 0;
"""),
    (VRAM, """    util_encode::set_others(c_->priv_data, encoder_->name_);

    hw_device_ctx_ = av_hwdevice_ctx_alloc(encoder_->device_type_);
""", """    util_encode::set_others(c_->priv_data, encoder_->name_);
    util_encode::zy_set_speed(c_->priv_data, encoder_->name_, low_power_, limited_);

    hw_device_ctx_ = av_hwdevice_ctx_alloc(encoder_->device_type_);
"""),
    (VRAM, """  try {
    std::unique_ptr<FFmpegVRamEncoder, decltype(&ffmpeg_vram_destroy_encoder)> encoder(
        new FFmpegVRamEncoder(handle, luid, dataFormat, width,
                              height, kbs, framerate, gop),
        ffmpeg_vram_destroy_encoder);
    if (encoder) {
      if (encoder->init()) {
        return encoder.release();
      }
    }
  } catch (const std::exception &e) {
""", """  try {
    // ZyDesk: Intel's encoders are tried the fast way first, and with a limit for one picture.
    for (int way = 0; way < 4; way++) {
      const bool low_power = way % 2 == 0, limited = way < 2;
      std::unique_ptr<FFmpegVRamEncoder, decltype(&ffmpeg_vram_destroy_encoder)> encoder(
          new FFmpegVRamEncoder(handle, luid, dataFormat, width,
                                height, kbs, framerate, gop),
          ffmpeg_vram_destroy_encoder);
      encoder->low_power_ = low_power;
      encoder->limited_ = limited;
      const bool ready = encoder->init();
      const bool intel = encoder->encoder_ &&
                         util_encode::zy_is_intel(encoder->encoder_->name_);
      if (intel) {
        LOG_INFO(encoder->encoder_->name_ + (low_power ? ", low power: " : ", quickest preset: ") +
                 (ready ? "ready" : "not possible") + (limited ? "" : ", picture not limited"));
      }
      if (ready) {
        return encoder.release();
      }
      if (!intel) {
        break;
      }
    }
  } catch (const std::exception &e) {
"""),
    (RAM, """  int gpu_ = 0;
  RamEncodeCallback callback_ = NULL;
""", """  int gpu_ = 0;
  bool low_power_ = true; // ZyDesk: see util_encode::zy_set_speed
  bool limited_ = true;
  RamEncodeCallback callback_ = NULL;
"""),
    (RAM, """    util_encode::set_others(c_->priv_data, name_);
""", """    util_encode::set_others(c_->priv_data, name_);
    util_encode::zy_set_speed(c_->priv_data, name_, low_power_, limited_);
"""),
    (RAM, """extern "C" FFmpegRamEncoder *
ffmpeg_ram_new_encoder(const char *name, const char *mc_name, int width,
                       int height, int pixfmt, int align, int fps, int gop,
                       int rc, int quality, int kbs, int q, int thread_count,
                       int gpu, int *linesize, int *offset, int *length,
                       RamEncodeCallback callback) {
  FFmpegRamEncoder *encoder = NULL;
""", """static FFmpegRamEncoder *
zy_new_ram_encoder(bool low_power, bool limited, const char *name, const char *mc_name,
                   int width, int height, int pixfmt, int align, int fps, int gop,
                   int rc, int quality, int kbs, int q, int thread_count,
                   int gpu, int *linesize, int *offset, int *length,
                   RamEncodeCallback callback) {
  FFmpegRamEncoder *encoder = NULL;
"""),
    (RAM, """                                   gpu, callback);
    if (encoder) {
      if (encoder->init(linesize, offset, length)) {
""", """                                   gpu, callback);
    if (encoder) {
      encoder->low_power_ = low_power;
      encoder->limited_ = limited;
      if (encoder->init(linesize, offset, length)) {
"""),
    (RAM, """extern "C" int ffmpeg_ram_encode(FFmpegRamEncoder *encoder, const uint8_t *data,
""", """// ZyDesk: Intel's encoders are tried the fast way first, and with a limit for one picture.
extern "C" FFmpegRamEncoder *
ffmpeg_ram_new_encoder(const char *name, const char *mc_name, int width,
                       int height, int pixfmt, int align, int fps, int gop,
                       int rc, int quality, int kbs, int q, int thread_count,
                       int gpu, int *linesize, int *offset, int *length,
                       RamEncodeCallback callback) {
  const bool intel = util_encode::zy_is_intel(name);
  for (int way = 0; way < 4; way++) {
    const bool low_power = way % 2 == 0, limited = way < 2;
    FFmpegRamEncoder *encoder = zy_new_ram_encoder(
        low_power, limited, name, mc_name, width, height, pixfmt, align, fps, gop, rc, quality, kbs, q,
        thread_count, gpu, linesize, offset, length, callback);
    if (intel) {
      LOG_INFO(std::string(name) + (low_power ? ", low power: " : ", quickest preset: ") +
               (encoder ? "ready" : "not possible") + (limited ? "" : ", picture not limited"));
    }
    if (encoder || !intel) {
      return encoder;
    }
  }
  return NULL;
}

extern "C" int ffmpeg_ram_encode(FFmpegRamEncoder *encoder, const uint8_t *data,
"""),
]


def fail(text):
    print("::error::zy_encoder.py: " + text)
    sys.exit(1)


def library():
    """The folder cargo is going to compile the library from."""
    given = os.environ.get("ZY_HWCODEC_DIR")
    if given:
        return given
    cmd = ["cargo", "metadata", "--format-version", "1", "--locked", "--features", "hwcodec,vram",
           "--filter-platform", "x86_64-pc-windows-msvc"]
    done = subprocess.run(cmd, stdout=subprocess.PIPE)
    if done.returncode != 0:
        fail("cargo metadata failed")
    found = [p["manifest_path"] for p in json.loads(done.stdout.decode("utf-8"))["packages"] if p["name"] == "hwcodec"]
    if len(found) != 1:
        fail("the library hwcodec was found %d times" % len(found))
    return os.path.dirname(found[0])


def main():
    root = library()
    texts = {}
    for path, old, new in CHANGES:
        full = os.path.join(root, *path.split("/"))
        if path not in texts:
            if not os.path.isfile(full):
                fail(path + ": not there")
            with open(full, "rb") as f:
                data = f.read()
            text = data.decode("utf-8")
            texts[path] = [text.replace("\r\n", "\n"), "\r\n" in text]
            if MARK in text:
                print("hwcodec: already changed")
                return
        n = texts[path][0].count(old)
        if n != 1:
            fail("%s: a text to be replaced is there %d times: %r" % (path, n, old[:70]))
        texts[path][0] = texts[path][0].replace(old, new)
    for path, (text, crlf) in texts.items():
        with open(os.path.join(root, *path.split("/")), "wb") as f:
            f.write((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))
    print("hwcodec: %d changes in %d files" % (len(CHANGES), len(texts)))


if __name__ == "__main__":
    main()
''',
}

CN_ANCHOR = "    ].iter().cloned().collect();\n"


# ---------------------------------------------------------------- 执行

def fail(msg):
    print("::error::" + msg)
    sys.exit(1)


def read(path):
    with open(os.path.join(ROOT, path), "rb") as f:
        data = f.read()
    crlf = b"\r\n" in data
    return data.replace(b"\r\n", b"\n").decode("utf-8"), crlf


def write(path, text, crlf):
    data = text.encode("utf-8")
    if crlf:
        data = data.replace(b"\n", b"\r\n")
    with open(os.path.join(ROOT, path), "wb") as f:
        f.write(data)


def check_words(*words):
    for s in words:
        if '"' in s or "\\" in s or "{" in s or "}" in s or "\n" in s:
            fail(f"翻译词条里不能有引号、反斜杠、花括号或换行：{s}")


def main():
    repo = (os.environ.get("GITHUB_REPOSITORY") or "").strip()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9._-]{1,100}", repo):
        fail("读不到仓库名（GITHUB_REPOSITORY），没法生成源代码地址")
    source_url = "https://github.com/" + repo

    # 版本号：三段数字，如 1.0.12。最后一段最多两位，这样新旧版本才能比对正确
    version = (os.environ.get("ZY_VERSION") or "").strip()
    if not re.fullmatch(r"[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,2}", version) or not any(int(x) for x in version.split(".")):
        fail(f"版本号不合格：{version or '（空）'}。应当是三段数字，如 1.0.12，最后一段最多两位")

    # 升级签名钥匙的公开部分。没有它就不启用自动升级（编出来的软件不会去检查新版本）
    pubkey = (os.environ.get("ZY_UPDATE_PUBKEY") or "").strip().lower()
    if pubkey and not re.fullmatch(r"[0-9a-f]{64}", pubkey):
        fail("升级签名钥匙的公开部分格式不对（应当是 64 位十六进制）")
    update_enabled = bool(pubkey)
    key_bytes = bytes.fromhex(pubkey) if pubkey else bytes(32)

    # “关于”页显不显示“开源软件声明”这个入口。不填就是显示
    about_oss = (os.environ.get("ZY_ABOUT_OSS") or "1").strip()
    if about_oss not in ("0", "1"):
        fail(f"ZY_ABOUT_OSS 只能是 1（显示）或 0（不显示），现在是：{about_oss}")
    # 面向客户的两个开关。没给就用括号里的默认值
    hide_account = (os.environ.get("ZY_HIDE_ACCOUNT") or "1").strip()
    if hide_account not in ("0", "1"):
        fail(f"ZY_HIDE_ACCOUNT 只能是 1（不显示账号相关入口，默认）或 0（显示），现在是：{hide_account}")
    lock_server = (os.environ.get("ZY_LOCK_SERVER") or "0").strip()
    if lock_server not in ("0", "1"):
        fail(f"ZY_LOCK_SERVER 只能是 1（不显示服务器设置）或 0（显示，默认），现在是：{lock_server}")
    # 官网地址（可以不给）。只接受最普通的写法，这样它原样写进界面代码也不会出岔子
    website = (os.environ.get("ZY_WEBSITE") or "").strip()
    if website and not re.fullmatch(r"https?://[A-Za-z0-9]([A-Za-z0-9.-]{0,251}[A-Za-z0-9])?(:[0-9]{1,5})?(/[A-Za-z0-9._~/-]{0,200})?", website):
        fail(f"官网地址的写法不对：{website}。应当像 https://www.example.com 这样，以 http:// 或 https:// 开头，"
             "后面只有字母、数字、点、横线和斜杠")
    values = {
        "__ZY_SOURCE_URL__": source_url,
        "__ZY_WEBSITE__": website,
        "__ZY_VERSION__": version,
        "__ZY_ABOUT_OSS__": "true" if about_oss == "1" else "false",
        "__ZY_HIDE_ACCOUNT__": "true" if hide_account == "1" else "false",
        "__ZY_LOCK_SERVER__": "true" if lock_server == "1" else "false",
        "__ZY_UPDATE_ENABLED__": "true" if update_enabled else "false",
        "__ZY_PUBKEY_BYTES__": ", ".join(str(b) for b in key_bytes),
    }

    # 先在内存里把所有改动都做完；全部成功才写回文件，中途出错就一个文件都不动
    files = {}
    no_hbb = not os.path.isfile(os.path.join(ROOT, HBB_DIR, "Cargo.toml"))
    for path, what, old, new, count in PATCHES:
        if no_hbb and path.startswith(HBB_DIR + "/"):
            print(f"{path}: {what}（这次没有下载这个子仓库，跳过）")
            continue
        if path not in files:
            if not os.path.isfile(os.path.join(ROOT, path)):
                fail(f"{path}: 找不到这个文件")
            files[path] = read(path)
        text, crlf = files[path]
        n = text.count(old)
        if n != count:
            fail(f"{path}: “{what}”这一处，原文应当正好出现 {count} 次，实际出现 {n} 次"
                 "（官方代码有变化，或者这个脚本已经运行过一次；脚本需要更新）")
        for k, v in values.items():
            new = new.replace(k, v)
        files[path] = (text.replace(old, new), crlf)
        print(f"{path}: {what}")

    if not os.path.isfile(os.path.join(ROOT, CN)):
        fail(f"{CN}: 找不到这个文件")
    text, crlf = read(CN)
    for old_line, new_line in CN_RAW:
        if text.count(old_line + "\n") != 1:
            fail(f"{CN}: 找不到原来的中文说法：{old_line.strip()}（官方翻译有变化，脚本需要更新）")
        text = text.replace(old_line + "\n", new_line + "\n")
    for en, old_zh, new_zh in CN_CHANGE:
        check_words(en, old_zh, new_zh)
        old_line = f'        ("{en}", "{old_zh}"),\n'
        if text.count(old_line) != 1:
            fail(f"{CN}: 找不到原来的中文说法：{en} = {old_zh}（官方翻译有变化，脚本需要更新）")
        text = text.replace(old_line, f'        ("{en}", "{new_zh}"),\n')
    if text.count(CN_ANCHOR) != 1:
        fail(f"{CN}: 找不到词条表的结尾，没法加入新翻译")
    lines = []
    seen = set()
    for en, zh in CN_NEW:
        check_words(en, zh)
        if en in seen or f'("{en}", ' in text:
            fail(f"{CN}: 词条“{en}”已经存在，不能重复添加")
        seen.add(en)
        lines.append(f'        ("{en}", "{zh}"),\n')
    files[CN] = (text.replace(CN_ANCHOR, "".join(lines) + CN_ANCHOR), crlf)
    print(f"{CN}: 改了 {len(CN_CHANGE) + len(CN_RAW)} 条中文说法，加入 {len(CN_NEW)} 条新翻译")

    leftover = [k for k in values if any(k in t for t, _ in files.values())]
    if leftover:
        fail(f"脚本内部错误：还有没填上的占位符 {leftover}")

    # 整个换掉的图片文件：先核对官方那份是不是预期的那一个，全部核对完才动手
    binaries = []
    for path, what, old_sha256, new_b64 in BINARY:
        full = os.path.join(ROOT, path)
        if not os.path.isfile(full):
            fail(f"{path}: 找不到这个文件")
        with open(full, "rb") as f:
            got = hashlib.sha256(f.read()).hexdigest()
        if got != old_sha256:
            fail(f"{path}: “{what}”这一处，官方的文件和预期的不一样"
                 "（官方换过这张图，或者这个脚本已经运行过一次；脚本需要更新）")
        try:
            data = base64.b64decode("".join(new_b64.split()), validate=True)
        except ValueError:
            fail(f"脚本内部错误：{path} 的新内容读不出来")
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            fail(f"脚本内部错误：{path} 的新内容不是 PNG 图片")
        binaries.append((full, data))
        print(f"{path}: {what}")

    for path in NEW_FILES:
        if os.path.exists(os.path.join(ROOT, path)):
            fail(f"{path}: 这个文件已经有了（官方加了同名的文件，或者这个脚本已经运行过一次；脚本需要更新）")

    for path, (text, crlf) in files.items():
        write(path, text, crlf)
    for path, text in NEW_FILES.items():
        os.makedirs(os.path.dirname(os.path.join(ROOT, path)), exist_ok=True)
        write(path, text, False)
        print(f"{path}: 新文件")
    for full, data in binaries:
        with open(full, "wb") as f:
            f.write(data)
    print(f"改动完成（脚本版本 {UI_VERSION}，软件版本 {version}，自动升级{'已启用' if update_enabled else '未启用'}）："
          f"{len(PATCHES)} 处代码，共 {len(files)} 个文件，另有 {len(NEW_FILES)} 个新文件、{len(binaries)} 个图片文件")

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(f"- 改动脚本版本：{UI_VERSION}（改了 {len(PATCHES)} 处代码、{len(CN_CHANGE) + len(CN_RAW) + len(CN_NEW)} 条中文文字）\n")
            f.write(f"- 软件版本号：`{version}`\n")
            f.write("- 自动升级：" + ("已启用（只认你的签名钥匙）\n" if update_enabled else "未启用（仓库里还没有配置签名钥匙 ZYDESK_UPDATE_KEY）\n"))
            f.write("- “关于”页的“开源软件声明”入口：" + ("显示\n" if about_oss == "1" else "不显示（声明只随安装目录里的文件和安装界面的协议提供）\n"))
            f.write("- 账号相关的入口（登录、我的设备、可访问的设备）：" + ("不显示\n" if hide_account == "1" else "显示\n"))
            f.write("- 设置里的服务器地址等选项：" + ("不显示（服务器已内置，改文件名也不能换服务器；当前服务器用不了的几项也不显示）\n" if lock_server == "1" else "显示\n"))
            f.write("- “关于”页的“官方网站”链接：" + (f"{website}\n" if website else "不显示（没有填官网地址）\n"))


if __name__ == "__main__":
    main()
