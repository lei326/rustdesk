#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZyDesk 服务器程序改动脚本（版本 3）。

放在仓库的 .github/workflows/ 目录里，由 my-windows-build.yml 的“编译服务器程序”那一步自动调用：
先取官方开源版服务器（rustdesk/rustdesk-server）的一个固定版本（下面的 BASE），用本脚本改几处代码，再编译。

一、中继（hbbr）：长距离、会丢包的线路也要流畅
  两台电脑相隔很远时（比如国内和欧洲），路上会丢数据包。原来的中继只走 TCP，丢一点包速度就掉得很厉害，
  画面一卡就是好几秒。现在中继在同一个端口号上多接受一种走 UDP 的连接，由软件自己决定什么时候发、
  哪些要补发，丢了的包大多不用重新要就能还原（见 src/zy_link.rs）。
  原来的 TCP 照常可用；不支持 UDP 的旧版软件、不通 UDP 的网络，自动还是走 TCP。
  钥匙检查、黑名单、限速、配对，两种方式完全一样。
  （版本 2）跨国线路丢包常常是一连丢好几个。版本 1 的“修复包”只管一小组数据包，连着丢就还原不了，
  要等对方重发，一来一回四分之一秒，画面就停一下。现在每个修复包都管最近发出去的全部数据包，
  丢了的靠后面几帧带来的修复包就能还原；收的一方不断报告丢了多少、等了几次，发的一方据此决定
  多发多少，线路满了就自动少发。两端都是新版本才用新办法，有一端是旧版本就还用原来的。
  （版本 3）延迟偶尔跳高一两百毫秒：以前隔十来秒就要重新量一次线路的往返时间，量的 0.2 秒里只用
  一半的速度；停顿之后只有几张小画面时，还会以为线路变慢了，接着来的大画面就传得慢。现在最近
  量到过差不多的值就不用重新量，停顿之后的头几个数据包也不拿来算线路有多快。
  传输格式没有变，新旧版本的软件都能连。

二、注册服务器（hbbs）：帮两台电脑“直连”（数据不经过服务器）
  直连需要服务器在中间帮它们互相告知地址。客户端本来就会三种直连：TCP、UDP、IPv6；
  官方开源版服务器只帮忙转告 TCP 那一种需要的信息，UDP 和 IPv6 需要的信息收到了也不转发，
  所以这两种一直用不了。改了这些：
  1. 主控端用 UDP 来问“你看到我的端口是多少”时，如实回答。
  2. 把主控端的 UDP 端口、IPv6 地址转告给被控端。
  3. 被控端用 UDP 送来的回答，转告给正在等它的主控端，并注明这是 UDP 地址；IPv6 地址也一起转告。
     官方特意不处理这种 UDP 消息，是怕有人冒充别人的地址，让服务器往外乱发数据。
     这里的做法是：只通过主控端自己那条 TCP 连接回复，绝不用 UDP 往外发；没有人在等的，直接丢掉。
  4. 双方报上来的 IPv6 地址先检查：必须是公网地址，才转告给对方。
  5. 日志里给每次连接记一两行，说明有没有带 UDP 端口、IPv6 地址，方便查“为什么没有直连”。
     日志里只写设备代码，不写 IP 地址。

不影响的：设备代码、钥匙、数据库都和原来一样；旧版 ZyDesk 照样能连。

用法：ZY_ROOT=服务器源码目录 python3 zydesk_server.py
本文件和它改出来的服务器程序一样，按 GNU AGPL-3.0 许可发布。
"""
import hashlib
import os
import re
import sys

SERVER_VERSION = "3"

# 官方开源版服务器的固定版本（2026-12-05 的提交，版本号 1.1.17）。
# 编译文件从这里读取，换版本时只改这一处（换了以后要重新核对下面的每一处改动）。
BASE = "691a45e851f68fd7144d5936990a7f7eab9278b4"

ROOT = os.environ.get("ZY_ROOT", ".")
RS = "src/rendezvous_server.rs"
RL = "src/relay_server.rs"

PATCHES = []


def patch(path, what, old, new, count=1):
    """count：原文应当出现的次数（全部替换）。"""
    PATCHES.append((path, what, old, new, count))


patch(RS, "三个小工具：检查端口、检查 IPv6 地址、日志里怎么写设备代码", r"""// An online query for about 5000 ids is the largest message a client sends here.
""", r"""/// ZyDesk: the version of the changes made to the official server program.
const ZY_SERVER_VERSION: &str = "__ZY_SERVER_VERSION__";

/// ZyDesk: a UDP port a client reports for itself, or 0 when it cannot be one.
fn zy_udp_port(port: i32) -> i32 {
    if (1..=65535).contains(&port) {
        port
    } else {
        0
    }
}

/// ZyDesk: an IPv6 address a client reports for itself. The other side is going to send packets
/// there, so it is passed on only when it is a public one (2000::/3) and has a port; anything
/// else becomes empty, which both sides read as "no IPv6".
fn zy_public_v6(bytes: Bytes) -> Bytes {
    if bytes.len() == 18 {
        if let SocketAddr::V6(addr) = AddrMangle::decode(&bytes) {
            if addr.port() > 0 && (addr.ip().segments()[0] & 0xe000) == 0x2000 {
                return bytes;
            }
        }
    }
    Bytes::new()
}

/// ZyDesk: a device id as it is written to the log. What a client sends is not trusted: only the
/// characters an id is made of, and not more than an id needs.
fn zy_log_id(id: &str) -> String {
    id.chars()
        .take(32)
        .map(|c| {
            if c.is_ascii_alphanumeric() || c == '-' || c == '_' {
                c
            } else {
                '?'
            }
        })
        .collect()
}

// An online query for about 5000 ids is the largest message a client sends here.
""")

patch(RS, "启动时在日志里写明这是改过的程序", r"""        log::info!("Listening on tcp/udp {}", listener.local_addr()?);
""", r"""        log::info!("Listening on tcp/udp {}", listener.local_addr()?);
        log::info!(
            "ZyDesk server program {}: direct connections over UDP and IPv6 are supported",
            ZY_SERVER_VERSION
        );
""")

patch(RS, "UDP：回答“我的端口是多少”，并处理被控端的直连回答", r"""                Some(rendezvous_message::Union::PunchHoleSent(phs)) => {
                    // UDP PunchHoleSent is intentionally unsupported to avoid UDP reflection/amplification
                }
""", r"""                Some(rendezvous_message::Union::TestNatRequest(_)) => {
                    // ZyDesk: the controlling side asks which public port its UDP socket is seen
                    // from; that port is what the controlled side will aim at. The answer is
                    // about as small as the question, so there is nothing to amplify, and one
                    // that cannot be sent must not take the listening socket down.
                    let mut msg_out = RendezvousMessage::new();
                    msg_out.set_test_nat_response(TestNatResponse {
                        port: addr.port() as _,
                        ..Default::default()
                    });
                    allow_err!(socket.send(&msg_out, addr).await);
                }
                Some(rendezvous_message::Union::PunchHoleSent(phs)) => {
                    self.zy_handle_udp_hole_sent(phs, addr).await;
                }
""")

patch(RS, "TCP 的直连回答：注明不是 UDP", r"""                Some(rendezvous_message::Union::PunchHoleSent(phs)) => {
                    allow_err!(self.handle_hole_sent(phs, addr, None).await);
                }
""", r"""                Some(rendezvous_message::Union::PunchHoleSent(phs)) => {
                    allow_err!(self.handle_hole_sent(phs, addr, None, false).await);
                }
""")

patch(RS, "被控端说“请走中继”时，它的 IPv6 地址先检查再转告", r"""                    let addr_b = AddrMangle::decode(&rr.socket_addr);
                    rr.socket_addr = Default::default();
                    let id = rr.id();
                    if !id.is_empty() {
""", r"""                    let addr_b = AddrMangle::decode(&rr.socket_addr);
                    rr.socket_addr = Default::default();
                    // ZyDesk: a relayed answer can still carry an IPv6 address to connect to
                    // directly.
                    rr.socket_addr_v6 = zy_public_v6(std::mem::take(&mut rr.socket_addr_v6));
                    let id = rr.id();
                    if !id.is_empty() {
                        log::info!(
                            "direct: {} answers with the relay, ipv6: {}",
                            zy_log_id(id),
                            !rr.socket_addr_v6.is_empty()
                        );
""")

patch(RS, "被控端的直连回答：注明是不是 UDP，带上 IPv6 地址", r"""    #[inline]
    async fn handle_hole_sent<'a>(
        &mut self,
        phs: PunchHoleSent,
        addr: SocketAddr,
        socket: Option<&'a mut FramedSocket>,
    ) -> ResultType<()> {
""", r"""    /// ZyDesk: the controlled side's answer to a UDP punch. It has to come in over UDP: the
    /// public address this datagram is seen from is the one the controlling side must aim at.
    /// The reply goes only to a controlling side that is waiting for it on its own TCP
    /// connection, never back out over UDP, so nothing can be reflected off this port; and a
    /// datagram that names nobody who is waiting is dropped before anything is looked up.
    #[inline]
    async fn zy_handle_udp_hole_sent(&mut self, phs: PunchHoleSent, addr: SocketAddr) {
        let addr_a = try_into_v4(AddrMangle::decode(&phs.socket_addr));
        if !self.tcp_punch.lock().await.contains_key(&addr_a) {
            return;
        }
        allow_err!(self.handle_hole_sent(phs, addr, None, true).await);
    }

    #[inline]
    async fn handle_hole_sent<'a>(
        &mut self,
        phs: PunchHoleSent,
        addr: SocketAddr,
        socket: Option<&'a mut FramedSocket>,
        is_udp: bool,
    ) -> ResultType<()> {
""")

patch(RS, "把上面两样写进给主控端的回复", r"""        let mut p = PunchHoleResponse {
            socket_addr: AddrMangle::encode(addr).into(),
            pk: self.get_pk(&phs.version, phs.id).await,
            relay_server: phs.relay_server.clone(),
            ..Default::default()
        };
        if let Ok(t) = phs.nat_type.enum_value() {
            p.set_nat_type(t);
        }
""", r"""        let socket_addr_v6 = zy_public_v6(phs.socket_addr_v6);
        log::info!(
            "direct: {} answers over {}, ipv6: {}",
            zy_log_id(&phs.id),
            if is_udp { "UDP" } else { "TCP" },
            !socket_addr_v6.is_empty()
        );
        let mut p = PunchHoleResponse {
            socket_addr: AddrMangle::encode(addr).into(),
            pk: self.get_pk(&phs.version, phs.id).await,
            relay_server: phs.relay_server.clone(),
            // ZyDesk: tells the controlling side that `socket_addr` is a UDP address.
            is_udp,
            socket_addr_v6,
            ..Default::default()
        };
        if let Ok(t) = phs.nat_type.enum_value() {
            p.set_nat_type(t);
        }
""")

patch(RS, "同一个网络里的回答：带上 IPv6 地址", r"""        let mut p = PunchHoleResponse {
            socket_addr: la.local_addr.clone(),
            pk: self.get_pk(&la.version, la.id).await,
            relay_server: la.relay_server,
            ..Default::default()
        };
""", r"""        let mut p = PunchHoleResponse {
            socket_addr: la.local_addr.clone(),
            pk: self.get_pk(&la.version, la.id).await,
            relay_server: la.relay_server,
            // ZyDesk: two networks can share one public IPv4 address (a carrier's), so the
            // local address may lead nowhere while IPv6 does.
            socket_addr_v6: zy_public_v6(la.socket_addr_v6),
            ..Default::default()
        };
""")

patch(RS, "强制走中继时，不转告 UDP 端口和 IPv6 地址", r"""            let mut relay_server = self.get_relay_server(addr.ip(), peer_addr.ip());
            if ALWAYS_USE_RELAY.load(Ordering::SeqCst) || (peer_is_lan ^ is_lan) {
                if peer_is_lan {
                    // https://github.com/rustdesk/rustdesk-server/issues/24
                    relay_server = self.inner.local_ip.clone()
                }
                ph.nat_type = NatType::SYMMETRIC.into(); // will force relay
            }
""", r"""            let mut relay_server = self.get_relay_server(addr.ip(), peer_addr.ip());
            // ZyDesk: what the controlled side needs to connect directly over UDP and IPv6.
            let mut force_relay = ph.force_relay;
            if ALWAYS_USE_RELAY.load(Ordering::SeqCst) || (peer_is_lan ^ is_lan) {
                if peer_is_lan {
                    // https://github.com/rustdesk/rustdesk-server/issues/24
                    relay_server = self.inner.local_ip.clone()
                }
                ph.nat_type = NatType::SYMMETRIC.into(); // will force relay
                force_relay = true;
            }
            let (udp_port, socket_addr_v6) = if force_relay {
                (0, Bytes::new())
            } else {
                (zy_udp_port(ph.udp_port), zy_public_v6(ph.socket_addr_v6))
            };
            log::info!(
                "direct: request for {}, udp: {}, ipv6: {}, router: {:?}, relay only: {}",
                zy_log_id(&id),
                udp_port > 0,
                !socket_addr_v6.is_empty(),
                ph.nat_type.enum_value_or_default(),
                force_relay
            );
""")

patch(RS, "转告被控端（同一个网络）", r"""                msg_out.set_fetch_local_addr(FetchLocalAddr {
                    socket_addr,
                    relay_server,
                    ..Default::default()
                });
""", r"""                msg_out.set_fetch_local_addr(FetchLocalAddr {
                    socket_addr,
                    relay_server,
                    socket_addr_v6,
                    ..Default::default()
                });
""")

patch(RS, "转告被控端（不同的网络）", r"""                msg_out.set_punch_hole(PunchHole {
                    socket_addr,
                    nat_type: ph.nat_type,
                    relay_server,
                    ..Default::default()
                });
""", r"""                msg_out.set_punch_hole(PunchHole {
                    socket_addr,
                    nat_type: ph.nat_type,
                    relay_server,
                    udp_port,
                    force_relay,
                    socket_addr_v6,
                    ..Default::default()
                });
""")


patch("src/hbbr.rs", "中继：两个新文件", """mod version;
""", """mod version;
mod zy_link;
mod zy_udp_relay;
""")

patch(RL, "中继：引用 UDP", """        net::{TcpListener, TcpStream},
""", """        net::{TcpListener, TcpStream, UdpSocket},
""")

patch(RL, "中继：启动时打开同一个端口号的 UDP", """    log::info!("Listening on websocket :{}", port2);
    let main_task = async move {
""", """    log::info!("Listening on websocket :{}", port2);
    let udp = match crate::zy_udp_relay::bind(bind_addr, port).await {
        Ok(udp) => {
            log::info!(
                "ZyDesk server program {}: listening on udp :{}",
                ZY_SERVER_VERSION,
                port
            );
            Some(udp)
        }
        Err(err) => {
            // TCP does without it.
            log::error!("ZyDesk: cannot listen on udp :{}: {}", port, err);
            None
        }
    };
    let main_task = async move {
""")

patch(RL, "中继：把 UDP 交给收连接的循环", """                crate::common::listen_console(bind_addr, port).await?,
                &key,
            )
""", """                crate::common::listen_console(bind_addr, port).await?,
                udp.clone(),
                &key,
            )
""")

patch(RL, "中继：收连接的循环里也接 UDP", """    listener_console: Option<TcpListener>,
    key: &str,
) {
    check_params();
    let limiter = <Limiter>::new(TOTAL_BANDWIDTH.load(Ordering::SeqCst) as _);
""", """    listener_console: Option<TcpListener>,
    udp: Option<Arc<UdpSocket>>,
    key: &str,
) {
    check_params();
    let limiter = <Limiter>::new(TOTAL_BANDWIDTH.load(Ordering::SeqCst) as _);
    let _udp = udp.map(|udp| crate::zy_udp_relay::serve(udp, key, &limiter));
""")

patch(RL, "中继：UDP 来的连接，检查和配对与 TCP 相同", """/// Prepares a TCP or WebSocket relay stream and begins pairing.
""", """/// ZyDesk: the version of the changes made to the official server program.
const ZY_SERVER_VERSION: &str = "__ZY_SERVER_VERSION__";

/// ZyDesk: whether an address is on the block list, as `handle_connection` checks it.
pub(crate) async fn zy_is_blocked(addr: SocketAddr) -> bool {
    let list = BLOCKLIST.read().await;
    list.contains(&hbb_common::try_into_v4(addr).ip().to_string())
        || list.contains(&addr.ip().to_string())
}

/// ZyDesk: pairs a connection that came in over UDP, with the same checks as one over TCP.
pub(crate) async fn zy_make_pair(
    stream: FramedStream,
    addr: SocketAddr,
    key: &str,
    limiter: Limiter,
) {
    make_pair_(stream, addr, key, limiter).await;
}

/// Prepares a TCP or WebSocket relay stream and begins pairing.
""")

patch("Cargo.toml", "UDP 连接用的库：和客户端用的是同一个", """flate2 = "1.0"
""", """flate2 = "1.0"
kcp-sys = { git = "https://github.com/rustdesk-org/kcp-sys", branch = "rustdesk-patches" }
""")

# 新增的文件。zy_link.rs 和客户端里的是同一个文件（客户端的在 zydesk_ui.py 里）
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
    "src/zy_udp_relay.rs": r'''//! ZyDesk: lets a computer reach the relay over UDP too, on the port number the relay uses for
//! TCP. Meant for long lines that lose packets; zy_link.rs explains what that improves.
//!
//! One socket serves everybody: datagrams are sorted by the address they come from, one
//! connection per address. After the greeting it is a relay connection like any other: the same
//! key, block list, limits and pairing apply.

use crate::zy_link::{self, Limits, Net, HEADER_LEN};
use async_speed_limit::Limiter;
use hbb_common::{
    bytes::BytesMut,
    log,
    tcp::FramedStream,
    tokio::{
        self,
        net::UdpSocket,
        sync::mpsc,
        task::JoinHandle,
        time::{interval, sleep, Duration},
    },
    udp::FramedSocket,
    ResultType,
};
use std::{
    collections::HashMap,
    net::{IpAddr, Ipv4Addr, Ipv6Addr, SocketAddr},
    sync::{Arc, Mutex},
};

// Byte 12 of a datagram says what it is.
const HELLO: u8 = 1;
const RESET: u8 = 16;
const PING: u8 = 32;

/// Greetings under way at the same time, in total and from one address. A datagram can carry a
/// false sender, so whoever only ever says hello must not cost more than this.
const MAX_GREETINGS: usize = 512;
const MAX_GREETINGS_PER_IP: usize = 32;
const GREETING_TIMEOUT: Duration = Duration::from_secs(8);
/// Datagrams waiting for one connection. Beyond this it does not keep up, and they count as lost.
const INBOX: usize = 1024;
const RECEIVE_BUFFER: usize = 4 * 1024 * 1024;
/// The server's own line is narrow and shared, so what goes beyond the data itself is kept to
/// input and other small things.
const LIMITS: Limits = Limits {
    extra: 64_000.0,
    extra_part: 0.0,
    first_window: 48 * 1024,
    greet_twice: false,
};

pub async fn bind(bind_addr: Option<IpAddr>, port: u16) -> ResultType<Arc<UdpSocket>> {
    let addrs = match bind_addr {
        Some(ip) => vec![ip],
        // The first takes IPv4 as well, unless the system has no IPv6 at all.
        None => vec![Ipv6Addr::UNSPECIFIED.into(), Ipv4Addr::UNSPECIFIED.into()],
    };
    let mut result = Err(hbb_common::anyhow::anyhow!("no address to listen on"));
    for ip in addrs {
        result = FramedSocket::new_reuse(SocketAddr::new(ip, port), false, RECEIVE_BUFFER).await;
        if result.is_ok() {
            break;
        }
    }
    match result? {
        FramedSocket::Direct(framed) => Ok(Arc::new(framed.into_inner())),
        _ => hbb_common::bail!("not a plain UDP socket"),
    }
}

/// Stops taking new connections when it is dropped; those that stand go on.
pub struct Serving(JoinHandle<()>);

impl Drop for Serving {
    fn drop(&mut self) {
        self.0.abort();
    }
}

pub fn serve(socket: Arc<UdpSocket>, key: &str, limiter: &Limiter) -> Serving {
    Serving(tokio::spawn(run(socket, key.to_owned(), limiter.clone())))
}

struct Peer {
    /// Tells a new connection from the same address and port from a repeated greeting.
    number: [u8; 4],
    inbox: mpsc::Sender<BytesMut>,
}

type Greetings = Arc<Mutex<HashMap<IpAddr, usize>>>;

/// One greeting under way; dropping it gives the place back.
struct Place(Greetings, IpAddr);

impl Place {
    fn take(greetings: &Greetings, ip: IpAddr) -> Option<Self> {
        let mut map = greetings.lock().unwrap_or_else(|e| e.into_inner());
        if map.values().sum::<usize>() >= MAX_GREETINGS {
            return None;
        }
        let n = map.entry(ip).or_default();
        if *n >= MAX_GREETINGS_PER_IP {
            return None;
        }
        *n += 1;
        Some(Self(greetings.clone(), ip))
    }
}

impl Drop for Place {
    fn drop(&mut self) {
        let mut map = self.0.lock().unwrap_or_else(|e| e.into_inner());
        if let Some(n) = map.get_mut(&self.1) {
            *n -= 1;
            if *n == 0 {
                map.remove(&self.1);
            }
        }
    }
}

async fn run(socket: Arc<UdpSocket>, key: String, limiter: Limiter) {
    let mut peers: HashMap<SocketAddr, Peer> = HashMap::new();
    let greetings = Greetings::default();
    let mut tidy = interval(Duration::from_secs(5));
    let mut buf = vec![0u8; 2048];
    loop {
        let (n, addr) = tokio::select! {
            received = socket.recv_from(&mut buf) => match received {
                Ok(received) => received,
                Err(err) => {
                    log::debug!("udp relay: {err}");
                    sleep(Duration::from_millis(10)).await;
                    continue;
                }
            },
            _ = tidy.tick() => {
                peers.retain(|_, peer| !peer.inbox.is_closed());
                continue;
            }
        };
        if n < HEADER_LEN {
            continue;
        }
        let datagram = &buf[..n];
        let hello = datagram[12] == HELLO;
        if let Some(peer) = peers.get(&addr) {
            if !(hello && peer.number != datagram[..4]) && !peer.inbox.is_closed() {
                peer.inbox.try_send(BytesMut::from(datagram)).ok();
                continue;
            }
        }
        if !hello {
            // Left over from before a restart of this program: say so, or the other end would
            // wait for an answer that never comes. The answer is no longer than the question.
            if datagram[12] == PING && n == HEADER_LEN {
                buf[12] = RESET;
                socket.send_to(&buf[..n], addr).await.ok();
            }
            continue;
        }
        let ip = hbb_common::try_into_v4(addr).ip();
        if crate::relay_server::zy_is_blocked(addr).await {
            continue;
        }
        let Some(place) = Place::take(&greetings, ip) else {
            continue;
        };
        let datagram = &buf[..n];
        let (inbox, arrivals) = mpsc::channel(INBOX);
        inbox.try_send(BytesMut::from(datagram)).ok();
        let mut number = [0; 4];
        number.copy_from_slice(&datagram[..4]);
        peers.insert(addr, Peer { number, inbox });
        let net = Net::Shared {
            socket: socket.clone(),
            peer: addr,
            inbox: arrivals,
        };
        let (key, limiter) = (key.clone(), limiter.clone());
        tokio::spawn(async move {
            let opened = zy_link::open(net, LIMITS, false, GREETING_TIMEOUT).await;
            drop(place);
            match opened {
                Ok(stream) => {
                    log::info!("udp relay: {addr} connected");
                    let stream = FramedStream::from(stream, addr);
                    crate::relay_server::zy_make_pair(stream, addr, &key, limiter).await;
                }
                Err(err) => log::debug!("udp relay: greeting from {addr} not finished: {err}"),
            }
        });
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use hbb_common::{protobuf::Message as _, rendezvous_proto::*, timeout, tokio::net::TcpStream};

    async fn relay(key: &str) -> (Serving, SocketAddr) {
        let socket = bind(Some(Ipv4Addr::LOCALHOST.into()), 0).await.unwrap();
        let addr = socket.local_addr().unwrap();
        (serve(socket, key, &Limiter::new(1e9)), addr)
    }

    async fn over_udp(addr: SocketAddr) -> FramedStream {
        let socket = UdpSocket::bind("127.0.0.1:0").await.unwrap();
        socket.connect(addr).await.unwrap();
        let net = Net::to_server(socket);
        let stream = zy_link::open(net, zy_link::CLIENT, true, Duration::from_secs(5)).await.unwrap();
        FramedStream::from(stream, addr)
    }

    fn request(uuid: &str, key: &str) -> RendezvousMessage {
        let mut msg = RendezvousMessage::new();
        msg.set_request_relay(RequestRelay {
            uuid: uuid.to_owned(),
            licence_key: key.to_owned(),
            ..Default::default()
        });
        msg
    }

    /// Both ways, small and large, then the end: what a session needs.
    async fn talk(mut a: FramedStream, mut b: FramedStream) {
        for size in [1, 40, 5_000, 300_000] {
            let data: Vec<u8> = (0..size).map(|i| (i * 7 % 251) as u8).collect();
            a.send_bytes(data.clone().into()).await.unwrap();
            assert_eq!(b.next_timeout(10_000).await.unwrap().unwrap(), data[..]);
            b.send_bytes(data.clone().into()).await.unwrap();
            assert_eq!(a.next_timeout(10_000).await.unwrap().unwrap(), data[..]);
        }
        a.send_bytes("goodbye".into()).await.unwrap();
        drop(a);
        assert_eq!(b.next_timeout(10_000).await.unwrap().unwrap(), "goodbye"[..]);
        let end = timeout(10_000, b.next()).await.expect("the other end closing must arrive here");
        assert!(!matches!(end, Some(Ok(_))));
    }

    #[tokio::test]
    async fn udp_meets_udp_and_tcp() {
        let (_serving, addr) = relay("k").await;
        let mut a = over_udp(addr).await;
        a.send(&request("both-udp", "k")).await.unwrap();
        let mut b = over_udp(addr).await;
        b.send(&request("both-udp", "k")).await.unwrap();
        talk(a, b).await;

        // The TCP side comes in through the function its listener uses.
        let listener = hbb_common::tcp::new_listener("127.0.0.1:0", false).await.unwrap();
        let tcp_addr = listener.local_addr().unwrap();
        tokio::spawn(async move {
            let (stream, from) = listener.accept().await.unwrap();
            let stream = FramedStream::from(stream, from);
            crate::relay_server::zy_make_pair(stream, from, "k", Limiter::new(1e9)).await;
        });
        let mut a = FramedStream::from(TcpStream::connect(tcp_addr).await.unwrap(), tcp_addr);
        a.send(&request("tcp-udp", "k")).await.unwrap();
        let mut b = over_udp(addr).await;
        b.send(&request("tcp-udp", "k")).await.unwrap();
        talk(b, a).await;
    }

    #[tokio::test]
    async fn a_wrong_key_is_turned_away() {
        let (_serving, addr) = relay("k").await;
        let mut a = over_udp(addr).await;
        a.send(&request("no-key", "other")).await.unwrap();
        let end = timeout(10_000, a.next()).await.expect("must be closed");
        assert!(!matches!(end, Some(Ok(_))));
    }

    #[tokio::test]
    async fn strangers_are_answered_only_as_far_as_needed() {
        let (_serving, addr) = relay("").await;
        let socket = UdpSocket::bind("127.0.0.1:0").await.unwrap();
        socket.connect(addr).await.unwrap();
        let mut buf = [0u8; 100];
        // Not a greeting: silence.
        for junk in [&[0u8; 3][..], &[9u8; 14][..], &[8u8; 200][..]] {
            socket.send(junk).await.unwrap();
            assert!(timeout(300, socket.recv(&mut buf)).await.is_err());
        }
        // A sign of life asked for on a connection nobody knows: "no such thing".
        let mut ping = [1u8; 14];
        ping[12] = PING;
        socket.send(&ping).await.unwrap();
        let n = timeout(1_000, socket.recv(&mut buf)).await.unwrap().unwrap();
        assert_eq!((n, buf[12]), (14, RESET));
        // One address gets only so many greetings answered.
        let mut answered = 0;
        for i in 0..MAX_GREETINGS_PER_IP as u32 + 20 {
            let socket = UdpSocket::bind("127.0.0.1:0").await.unwrap();
            let mut hello = [0u8; 14];
            hello[..4].copy_from_slice(&i.to_le_bytes());
            hello[12] = HELLO;
            socket.send_to(&hello, addr).await.unwrap();
            if timeout(150, socket.recv_from(&mut buf)).await.is_ok() {
                answered += 1;
            }
        }
        assert_eq!(answered, MAX_GREETINGS_PER_IP);
    }
}
''',
}

# 上面那个库要求几个别的库也稍微新一点。每个库用哪个版本，全都固定在 Cargo.lock 里：
# 先去掉左边这些，再放进下面这些，最后核对整个文件的校验值
LOCK_REMOVE = [
    ("anyhow", "1.0.57"),
    ("cc", "1.2.9"),
    ("hbbs", "1.1.17"),
    ("lock_api", "0.4.7"),
    ("machine-uid", "0.3.0"),
    ("parking_lot", "0.12.0"),
    ("parking_lot_core", "0.9.3"),
    ("quinn-udp", "0.5.16"),
    ("tokio", "1.53.1"),
    ("tokio-util", "0.7.1"),
    ("tracing", "0.1.41"),
    ("tracing-attributes", "0.1.28"),
    ("windows-sys", "0.36.1"),
    ("windows_aarch64_msvc", "0.36.1"),
    ("windows_i686_gnu", "0.36.1"),
    ("windows_i686_msvc", "0.36.1"),
    ("windows_x86_64_gnu", "0.36.1"),
    ("windows_x86_64_msvc", "0.36.1"),
]
LOCK_ADD = """\
name = "anyhow"
version = "1.0.95"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "34ac096ce696dc2fcabef30516bb13c0a68a11d30131d3df6f04711467681b04"

name = "auto_impl"
version = "1.4.0"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "683bf733a032aec4f8954e5c0ec9d5c2183c341c49d0939ad77acc0a19fa338a"
dependencies = [
 "proc-macro2 1.0.93",
 "quote 1.0.47",
 "syn 3.0.2",
]

name = "bindgen"
version = "0.72.1"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "993776b509cfb49c750f11b8f07a46fa23e0a1386ffc01fb1e7d343efc387895"
dependencies = [
 "bitflags 2.13.1",
 "cexpr",
 "clang-sys",
 "itertools",
 "proc-macro2 1.0.93",
 "quote 1.0.47",
 "regex",
 "rustc-hash 2.1.4",
 "shlex",
 "syn 2.0.119",
]

name = "cc"
version = "1.2.10"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "13208fcbb66eaeffe09b99fffbe1af420f00a7b35aa99ad683dfc1aa76145229"
dependencies = [
 "jobserver",
 "libc",
 "shlex",
]

name = "dashmap"
version = "6.1.0"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "5041cc499144891f3790297212f32a74fb938e5136a14943f338ef9e0ae276cf"
dependencies = [
 "cfg-if",
 "crossbeam-utils",
 "hashbrown 0.14.5",
 "lock_api",
 "once_cell",
 "parking_lot_core 0.9.8",
]

name = "hashbrown"
version = "0.14.5"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "e5274423e17b7c9fc20b6e7e208532f9b19825d82dfd615708b70edd83df41f1"

name = "hbbs"
version = "1.1.17"
dependencies = [
 "async-speed-limit",
 "async-trait",
 "axum",
 "base64 0.13.0",
 "bcrypt",
 "chrono",
 "clap 2.34.0",
 "deadpool",
 "dns-lookup",
 "flate2",
 "flexi_logger 0.22.3",
 "hbb_common",
 "headers",
 "http 0.2.7",
 "ipnetwork",
 "jsonwebtoken",
 "kcp-sys",
 "lazy_static",
 "local-ip-address",
 "mac_address",
 "machine-uid 0.2.0",
 "minreq",
 "once_cell",
 "ping",
 "regex",
 "reqwest",
 "rust-ini",
 "serde",
 "serde_derive",
 "serde_json",
 "sodiumoxide",
 "sqlx",
 "tempfile",
 "tokio-tungstenite 0.29.0",
 "tower-http 0.3.3",
 "tungstenite 0.29.0",
 "uuid",
 "whoami",
]

name = "kcp-sys"
version = "0.1.0"
source = "git+https://github.com/rustdesk-org/kcp-sys?branch=rustdesk-patches#938eda3e5e9757a612385503af7a6cb1189b2cdd"
dependencies = [
 "anyhow",
 "auto_impl",
 "bindgen 0.72.1",
 "bitflags 2.13.1",
 "bytes",
 "cc",
 "dashmap",
 "log",
 "parking_lot 0.12.3",
 "rand 0.8.5",
 "thiserror 2.0.19",
 "tokio",
 "tokio-util",
 "zerocopy",
]

name = "lock_api"
version = "0.4.10"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "c1cc9717a20b1bb222f333e6a92fd32f7d8a18ddc5a3191a11af45dcbf4dcd16"
dependencies = [
 "autocfg",
 "scopeguard",
]

name = "machine-uid"
version = "0.3.0"
source = "git+https://github.com/rustdesk-org/machine-uid#381ff579c1dc3a6c54db9dfec47c44bcb0246542"
dependencies = [
 "bindgen 0.59.2",
 "cc",
 "winreg 0.11.0",
]

name = "parking_lot"
version = "0.12.3"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "f1bf18183cf54e8d6059647fc3063646a1801cf30896933ec2311622cc4b9a27"
dependencies = [
 "lock_api",
 "parking_lot_core 0.9.8",
]

name = "parking_lot_core"
version = "0.9.8"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "93f00c865fe7cabf650081affecd3871070f26767e7b2070a3ffae14c654b447"
dependencies = [
 "cfg-if",
 "libc",
 "redox_syscall 0.3.5",
 "smallvec",
 "windows-targets 0.48.5",
]

name = "quinn-udp"
version = "0.5.16"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "af66907df18639dcf4db56ca65490cabc4b27a97dbadd96f2926cca73298f016"
dependencies = [
 "cfg_aliases",
 "libc",
 "once_cell",
 "socket2 0.5.8",
 "tracing",
 "windows-sys 0.52.0",
]

name = "redox_syscall"
version = "0.3.5"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "567664f262709473930a4bf9e51bf2ebf3348f2e748ccc50dea20646858f8f29"
dependencies = [
 "bitflags 1.3.2",
]

name = "tokio"
version = "1.53.1"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "202caea871b69668250d242070849eb495be178ed697a3e98aebce5bc81a0bed"
dependencies = [
 "bytes",
 "libc",
 "mio",
 "parking_lot 0.12.3",
 "pin-project-lite",
 "signal-hook-registry",
 "socket2 0.6.5",
 "tokio-macros",
 "windows-sys 0.61.2",
]

name = "tokio-util"
version = "0.7.13"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "d7fcaa8d55a2bdd6b83ace262b016eca0d79ee02818c5c1bcdf0305114081078"
dependencies = [
 "bytes",
 "futures-core",
 "futures-io",
 "futures-sink",
 "futures-util",
 "hashbrown 0.14.5",
 "pin-project-lite",
 "slab",
 "tokio",
]

name = "tracing"
version = "0.1.41"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "784e0ac535deb450455cbfa28a6f0df145ea1bb7ae51b821cf5e7927fdcfbdd0"
dependencies = [
 "log",
 "pin-project-lite",
 "tracing-core",
]

name = "zerocopy"
version = "0.7.35"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "1b9b4fd18abc82b8136838da5d50bae7bdea537c574d8dc1a34ed098d6c166f0"
dependencies = [
 "byteorder",
 "zerocopy-derive",
]

name = "zerocopy-derive"
version = "0.7.35"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "fa4f8080344d4671fb4e831a13ad1e68092748387dfc4f55e356242fae12ce3e"
dependencies = [
 "proc-macro2 1.0.93",
 "quote 1.0.47",
 "syn 2.0.119",
]
"""
LOCK_SHA256 = "aa91e29946d7baf03c23e0a716c50ec923aa60fd70ae178e965501e507dd8b1e"


def new_lock(text):
    head, rest = text.split("\n[[package]]\n", 1)
    blocks = [b.strip("\n") for b in rest.split("\n[[package]]\n")]

    def key(block):
        name, version = re.match(r'name = "(.+)"\nversion = "(.+)"', block).groups()
        return name, version

    def order(block):
        name, version = key(block)
        numbers = [int(x) for x in re.match(r"[0-9.]+", version).group().strip(".").split(".")]
        return name, numbers

    have = {key(b) for b in blocks}
    for item in LOCK_REMOVE:
        if item not in have:
            fail(f"Cargo.lock 里应当有 {item[0]} {item[1]}，实际没有（官方代码有变化；脚本需要更新）")
    blocks = [b for b in blocks if key(b) not in LOCK_REMOVE]
    for block in LOCK_ADD.strip("\n").split("\n\n"):
        place = next((i for i, b in enumerate(blocks) if order(b) > order(block)), len(blocks))
        blocks.insert(place, block)
    result = head + "".join("\n[[package]]\n" + b + "\n" for b in blocks)
    if hashlib.sha256(result.encode("utf-8")).hexdigest() != LOCK_SHA256:
        fail("Cargo.lock 改完以后和预期的不一样（官方代码有变化；脚本需要更新）")
    return result


def fail(msg):
    print(f"::error::zydesk_server.py：{msg}")
    sys.exit(1)


def main():
    if not re.fullmatch(r"[0-9a-f]{40}", BASE):
        fail("BASE 应当是 40 位的提交编号")

    # 先在内存里把所有改动都做完；全部成功才写回文件，中途出错就一个文件都不动
    files = {}
    for path, what, old, new, count in PATCHES:
        full = os.path.join(ROOT, path)
        if path not in files:
            if not os.path.isfile(full):
                fail(f"{path}: 找不到这个文件（ZY_ROOT 应当指向官方服务器的源码目录）")
            with open(full, "rb") as f:
                raw = f.read()
            if b"\r\n" in raw:
                fail(f"{path}: 这个文件的换行方式和预期的不一样")
            files[path] = raw.decode("utf-8")
        n = files[path].count(old)
        if n != count:
            fail(f"{path}: “{what}”这一处，原文应当正好出现 {count} 次，实际出现 {n} 次"
                 "（官方代码有变化，或者这个脚本已经运行过一次；脚本需要更新）")
        files[path] = files[path].replace(old, new.replace("__ZY_SERVER_VERSION__", SERVER_VERSION))
        print(f"{path}: {what}")

    for path, text in NEW_FILES.items():
        if os.path.exists(os.path.join(ROOT, path)):
            fail(f"{path}: 这个文件已经有了（这个脚本已经运行过一次？）")
        files[path] = text
        print(f"{path}: 新文件")
    with open(os.path.join(ROOT, "Cargo.lock"), encoding="utf-8", newline="") as f:
        files["Cargo.lock"] = new_lock(f.read())
    print("Cargo.lock: 固定各个库的版本")

    for path, text in files.items():
        with open(os.path.join(ROOT, path), "wb") as f:
            f.write(text.encode("utf-8"))
    print(f"服务器程序改动完成（脚本版本 {SERVER_VERSION}）：{len(PATCHES)} 处代码，共 {len(files)} 个文件")

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write("## 服务器程序\n\n")
            f.write(f"- 服务器改动脚本版本：{SERVER_VERSION}（改了 {len(PATCHES)} 处代码），官方版本：`{BASE[:10]}`\n")


if __name__ == "__main__":
    main()
