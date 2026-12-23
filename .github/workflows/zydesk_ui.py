#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZyDesk 改动脚本（版本 6）。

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

每一处都是“找到原文 -> 换成新文”。原文找不到、或者次数不对时，脚本会报错停下，
不会编出改了一半的东西。它只改这次编译用的临时副本，不改仓库里的源码。

需要的环境变量（由编译脚本给出）：
  GITHUB_REPOSITORY   仓库名，用来生成源代码地址
  ZY_VERSION          这次编译的版本号，如 1.0.12
  ZY_UPDATE_PUBKEY    升级签名钥匙的“公开部分”（64 位十六进制）；没有就不启用自动升级
  ZY_ABOUT_OSS        “关于”页显不显示“开源软件声明”入口：1 显示（默认），0 不显示

本文件和它改出来的界面代码一样，按 GNU AGPL-3.0 许可发布。
"""
import os
import re
import sys

UI_VERSION = "6"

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
          const SizedBox(height: 4),
          if (!bind.isDisableSettings())
            Row(
              children: [
                Expanded(
                  child: Text(translate('Permanent password'),
                      style: const TextStyle(fontSize: 13)),
                ),
                TextButton(
                  onPressed: () {
                    DesktopSettingPage.switch2page(SettingsTabKey.safety);
                  },
                  child: Text(translate('Set')),
                ),
              ],
            ),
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

patch(SETTING, "设置页：暂不提供“后台静默自动更新”这个选项", r"""    final showAutoUpdate = (isWindows && bind.mainIsInstalled()) ||
    (isMacOS && bind.mainIsInstalled() && bind.mainIsInstalledDaemon(prompt: false) && !bind.isCustomClient());
""", r"""    // ZyDesk: the silent background update is not offered yet; new versions are
    // announced with a prompt on the home page instead.
    const showAutoUpdate = false;
""")

# ---------------------------------------------------------------- 7. 检查新版本（界面部分）

patch(COMMON, "改了名字的版本也检查新版本", r"""void checkUpdate() {
  if (!isWeb) {
    if (!bind.isCustomClient()) {
      platformFFI.registerEventHandler(
""", r"""/// ZyDesk: our own version number, baked in at build time.
const String kZyVersion = '__ZY_VERSION__';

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
""", r"""                    // ZyDesk: "Quit". Take the icon away first, then pause being
                    // controlled and close the windows. The background service stays
                    // installed, so no administrator prompt is needed.
                    #[cfg(windows)]
                    {
                        let _ = _tray_icon
                            .lock()
                            .unwrap()
                            .as_mut()
                            .map(|t| t.set_visible(false));
                        zy_quit();
                        *control_flow = ControlFlow::Exit;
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
    allow_err!(std::process::Command::new(&exe).arg("--tray").spawn());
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
        if let Err(err) = crate::platform::windows::install_me(&_options, _path, _silent, _debug) {
            log::error!("Installation failed: {err:#}");
            if !_silent
                && !err
                    .downcast_ref::<::windows::core::Error>()
                    .is_some_and(|err| {
                        err.code() == ::windows::Win32::Foundation::ERROR_CANCELLED.to_hresult()
                    })
            {
                crate::platform::windows::message_box(&format!(
                    "{}\n\n{err:#}!",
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
""", r"""/// ZyDesk: open the main window of the installed program, and come back once that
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
    const String zyLicenseUrl = 'https://www.gnu.org/licenses/agpl-3.0.html';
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
              onTap: () => launchUrlString(zyLicenseUrl),
              child: Tooltip(
                message: zyLicenseUrl,
                child: Text(
                  translate('Software License Agreement'),
                  style: TextStyle(fontSize: 13, color: zyAccent),
                ),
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

  /// Step 2: installing. Nothing to click; Windows asks for permission first.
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
        Text(
          translate('If Windows asks for permission, choose Yes.'),
          textAlign: TextAlign.center,
          style: zySmall,
        ),
        const SizedBox(height: 6),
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
    ("If Windows asks for permission, choose Yes.", "如果系统弹出权限确认，请选择“是”"),
    ("Installation complete", "安装完成"),
    ("Update complete", "更新完成"),
    ("is now installed on this device.", "已安装到本设备"),
    ("Open install location", "打开安装位置"),
    ("Launch now", "立即体验"),
    ("Installation failed, please try again.", "安装未能完成，请重试。"),
]

# 官方已有的中文说法，换成行业里通用的叫法：（英文原文，官方的中文，新的中文）
CN_CHANGE = [
    ("connecting_status", "正在接入 RustDesk 网络...", "正在连接服务器..."),
    ("not_ready_status", "未就绪，请检查网络连接", "未连接到服务器，请检查网络连接"),
    ("Service is not running", "服务未运行", "远程服务已暂停，本设备暂不可被远程控制"),
    ("Start service", "启动服务", "立即恢复"),
    ("Service is running", "服务正在运行", "正在后台运行"),
    ("install_tip", "你正在运行未安装版本，由于 UAC 限制，作为被控端，会在某些情况下无法控制鼠标键盘，或者录制屏幕，请点击下面的按钮将 RustDesk 安装到系统，从而规避上述问题。", "当前为免安装运行：关闭窗口即退出；受系统权限（UAC）限制，被控时可能无法操作部分窗口。建议安装后使用。"),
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
    ("elevated_foreground_window_tip", "远端桌面的当前窗口需要更高的权限才能操作, 暂时无法使用鼠标键盘, 可以请求对方最小化当前窗口, 或者在连接管理窗口点击提升。为避免这个问题，建议在远端设备上安装本软件。", "远程设备当前窗口需要更高权限，暂时无法操作键盘和鼠标。可请对方将该窗口最小化，或在连接管理窗口中点击“提权”。建议在远程设备上安装本软件，以避免此问题。"),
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
]

# 官方的中文里带引号、花括号或换行符号的词条，上面那种写法表达不了，这里整行替换：
# （官方的整行，新的整行）。左右两边都是源码里的原样写法
CN_RAW = [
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
]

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
    values = {
        "__ZY_SOURCE_URL__": source_url,
        "__ZY_VERSION__": version,
        "__ZY_ABOUT_OSS__": "true" if about_oss == "1" else "false",
        "__ZY_UPDATE_ENABLED__": "true" if update_enabled else "false",
        "__ZY_PUBKEY_BYTES__": ", ".join(str(b) for b in key_bytes),
    }

    # 先在内存里把所有改动都做完；全部成功才写回文件，中途出错就一个文件都不动
    files = {}
    for path, what, old, new, count in PATCHES:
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

    for path, (text, crlf) in files.items():
        write(path, text, crlf)
    print(f"改动完成（脚本版本 {UI_VERSION}，软件版本 {version}，自动升级{'已启用' if update_enabled else '未启用'}）："
          f"{len(PATCHES)} 处代码，共 {len(files)} 个文件")

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(f"- 改动脚本版本：{UI_VERSION}（改了 {len(PATCHES)} 处代码、{len(CN_CHANGE) + len(CN_RAW) + len(CN_NEW)} 条中文文字）\n")
            f.write(f"- 软件版本号：`{version}`\n")
            f.write("- 自动升级：" + ("已启用（只认你的签名钥匙）\n" if update_enabled else "未启用（仓库里还没有配置签名钥匙 ZYDESK_UPDATE_KEY）\n"))
            f.write("- “关于”页的“开源软件声明”入口：" + ("显示\n" if about_oss == "1" else "不显示（声明只随安装目录里的文件和安装界面的协议链接提供）\n"))


if __name__ == "__main__":
    main()
