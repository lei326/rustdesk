#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZyDesk 界面改动脚本（界面第 1 步）。

编译时由 my-windows-build.yml 调用，直接修改官方源码里的界面文件：
  1. 主色从蓝色改成青绿色
  2. 主界面换成新布局：左侧菜单 + “这台电脑”卡片 + “远程另一台电脑”卡片 + 设备列表
  3. 设备卡片上加一个小铅笔，可以给设备随便起备注名
  4. “关于”页：开源说明收进“开源许可”入口，点开才显示
  5. 主窗口最小 900x600（新布局需要更宽的窗口）
  6. 新界面文字的中文翻译

每一处都是“找到原文 -> 换成新文”。原文找不到、或者不止一处时，脚本会报错停下，
不会编出改了一半的东西。它只改这次编译用的临时副本，不改仓库里的源码。

本文件和它改出来的界面代码一样，按 GNU AGPL-3.0 许可发布。
"""
import os
import re
import sys

UI_VERSION = "1"

ROOT = os.environ.get("ZY_ROOT", ".")

HOME = "flutter/lib/desktop/pages/desktop_home_page.dart"
CONN = "flutter/lib/desktop/pages/connection_page.dart"
CARD = "flutter/lib/common/widgets/peer_card.dart"
SETTING = "flutter/lib/desktop/pages/desktop_setting_page.dart"
COMMON = "flutter/lib/common.dart"
MAIN = "flutter/lib/main.dart"
CN = "src/lang/cn.rs"

PATCHES = []


def patch(path, what, old, new):
    PATCHES.append((path, what, old, new))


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

  // ZyDesk: 0 remote control, 1 device list, 2 membership.
  int _zyNav = 0;
  final RxBool _zyShowPwd = false.obs;

  final RxBool _editHover = false.obs;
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
                offstage: _zyNav == 2,
                child: Container(
                  color: Theme.of(context).scaffoldBackgroundColor,
                  child: ConnectionPage(
                    leading: buildZyThisPcCard(context),
                    showTop: _zyNav == 0,
                  ),
                ),
              ),
              if (_zyNav == 2) buildZyVipPage(context),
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
          Center(child: buildPresetPasswordWarning()),
          const SizedBox(height: 12),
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
                final bool ready =
                    stateGlobal.svcStatus.value == SvcStatus.ready;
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
                          : (ready ? 'Can be controlled' : 'Not ready')),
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
                    onChanged: (bool v) {
                      start_service(v);
                    },
                  )),
            ],
          ),
        ],
      ),
    );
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
                      child: Text(translate("Start remote control")),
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

patch(SETTING, "关于页：开源许可入口", r"""              InkWell(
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
""", r"""              if (license.isNotEmpty)
                SelectionArea(child: Text(license))
                    .marginSymmetric(vertical: 4.0),
              InkWell(
                onTap: () {
                  _zyShowLicenses();
                },
                child: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text(
                      translate('Open-source licenses'),
                      style: linkStyle,
                    ),
                    const Icon(Icons.chevron_right, size: 18),
                  ],
                ).marginSymmetric(vertical: 4.0),
              ),
            ],
          ).marginOnly(left: _kContentHMargin)
""")

patch(SETTING, "关于页：开源许可弹窗", r"""class _AboutState extends State<_About> {
  @override
  Widget build(BuildContext context) {
""", r"""class _AboutState extends State<_About> {
  /// ZyDesk: the notices the licence asks for, one click away.
  void _zyShowLicenses() {
    final appName = bind.mainGetAppNameSync();
    const sourceUrl = '__ZY_SOURCE_URL__';
    const licenseUrl = 'https://www.gnu.org/licenses/agpl-3.0.html';
    msgBoxCommon(
        gFFI.dialogManager,
        'Open-source licenses',
        SelectionArea(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                  '$appName ${translate('is based on the open-source software')} RustDesk ${translate('with modifications.')}'),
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

  @override
  Widget build(BuildContext context) {
""")

# ---------------------------------------------------------------- 7. 中文翻译

# 界面代码里写的是英文（左边），中文界面显示右边；别的语言显示英文原文。
CN_NEW = [
    ("Remote Control", "远程控制"),
    ("Device List", "设备列表"),
    ("Membership", "会员中心"),
    ("This computer", "这台电脑"),
    ("Device code", "设备代码"),
    ("Can be controlled", "可以被远程"),
    ("Paused", "已暂停"),
    ("Not ready", "未就绪"),
    ("Permanent password", "固定密码"),
    ("Set", "设置"),
    ("Show", "显示"),
    ("Hide", "隐藏"),
    ("Copy", "复制"),
    ("Allow others to control this computer", "允许别人远程这台电脑"),
    ("Control another computer", "远程另一台电脑"),
    ("Control desktop", "控制桌面"),
    ("Start remote control", "开始远程"),
    ("Open-source licenses", "开源许可"),
    ("is based on the open-source software", "基于开源软件"),
    ("with modifications.", "修改而成。"),
    ("This software is released under the GNU AGPL-3.0 license, with no warranty. You may redistribute it under the terms of that license.",
     "本软件按 GNU AGPL-3.0 许可证发布，不提供任何担保。你可以按该许可证的条款再分发本软件。"),
    ("Source code", "源代码"),
    ("License text", "许可证全文"),
    ("Membership and the high-speed channel are under development.",
     "会员和高速通道正在开发中。"),
]

# 已有的中文说法，换成和新界面一致的叫法：（英文原文，原来的中文，新的中文）
CN_CHANGE = [
    ("One-time Password", "一次性密码", "临时密码"),
    ("Use one-time password", "使用一次性密码", "使用临时密码"),
    ("One-time password length", "一次性密码长度", "临时密码长度"),
    ("Set one-time password length", "设置一次性密码长度", "设置临时密码长度"),
    ("Numeric one-time password", "一次性密码为数字", "临时密码为数字"),
    ("Enter Remote ID", "输入对方 ID", "输入对方的设备代码"),
    ("Recent sessions", "最近访问过", "最近连过"),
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

    # 先在内存里把所有改动都做完；全部成功才写回文件，中途出错就一个文件都不动
    files = {}
    for path, what, old, new in PATCHES:
        if path not in files:
            if not os.path.isfile(os.path.join(ROOT, path)):
                fail(f"{path}: 找不到这个文件")
            files[path] = read(path)
        text, crlf = files[path]
        n = text.count(old)
        if n != 1:
            fail(f"{path}: “{what}”这一处，原文应当正好出现 1 次，实际出现 {n} 次"
                 "（官方代码有变化，或者界面脚本已经运行过一次；界面脚本需要更新）")
        files[path] = (text.replace(old, new.replace("__ZY_SOURCE_URL__", source_url)), crlf)
        print(f"{path}: {what}")

    if not os.path.isfile(os.path.join(ROOT, CN)):
        fail(f"{CN}: 找不到这个文件")
    text, crlf = read(CN)
    for en, old_zh, new_zh in CN_CHANGE:
        check_words(en, old_zh, new_zh)
        old_line = f'        ("{en}", "{old_zh}"),\n'
        if text.count(old_line) != 1:
            fail(f"{CN}: 找不到原来的中文说法：{en} = {old_zh}（官方翻译有变化，界面脚本需要更新）")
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
    print(f"{CN}: 改了 {len(CN_CHANGE)} 条中文说法，加入 {len(CN_NEW)} 条新翻译")

    for path, (text, crlf) in files.items():
        write(path, text, crlf)
    print(f"界面改动完成（界面脚本版本 {UI_VERSION}）：{len(PATCHES)} 处代码，共 {len(files)} 个文件")

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(f"- 界面脚本版本：{UI_VERSION}（改了 {len(PATCHES)} 处界面代码、{len(CN_CHANGE) + len(CN_NEW)} 条中文文字）\n")


if __name__ == "__main__":
    main()
