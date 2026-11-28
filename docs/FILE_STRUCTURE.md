# 工程文件结构详解（给自己看的）

> 这份文档回答一个问题：**"我想改某个东西，该去哪个文件哪一行？"**
>
> 面向答辩的模块说明在 [MODULES.md](MODULES.md)；这份是操作手册。

---

## 0. 三个最常去的地方

| 我要… | 去这里 |
|---|---|
| 改图像处理 / 判色 / 跟踪 | `fpga/project/user_source/hdl_source/isp/isp_top.v` |
| 改顶层接线 / 模式切换 / 人机 | `fpga/project/user_source/hdl_source/design_top_wrapper.v` |
| 改引脚 / 时序约束 | `constraints_source/pin.adc` / `td_project/camera_to_dsi_display.sdc` |

---

## 1. 交付结构：四个目录（这是决赛交付物）

整个作品由**四个目录**构成，每个目录是一个独立打开的工程：

```
.
├── fpga/    ← 感知层：采集 + ISP + 视觉算法 + 显示
├── car/     ← 控制层：底盘运动控制
├── host/    ← 监控层：上位机
└── docs/    ← 文档：说明 + 答辩 + 记录
```

### 1.1 一张表看清四个目录

| 目录 | 层 | 规模 | 入口文件（双击/打开这个） | 能单独用吗 |
|---|---|---|---|---|
| **`fpga/`** | 感知 | 269 文件 / 17.3 MB | `fpga/project/td_project/camera_to_dsi_display.al` | ✅ TD 6.2 打开可直接构建 |
| **`car/`** | 控制 | 48 文件 / 852 KB | `car/project/iar/cyt4bb7.eww` | ⚠ IAR 打开，**缺逐飞 SDK 不能直接编译** |
| **`host/`** | 监控 | 49 文件 / 552 KB | `host/server.py` 或 `host/启动上位机_网页版.bat` | ✅ `python server.py` 直接跑 |
| **`docs/`** | 文档 | 6 文件 / 476 KB | `docs/MODULES.md`、`docs/答辩演示.pptx` | ✅ 直接打开 |

### 1.2 每个目录里"真正有效"的代码量

体积大是因为**厂商 IP、加密核、字模 ROM、TD 生成的 IP** 占了绝大部分。自己写的：

| 内容 | 文件数 | 行数 |
|---|---|---|
| FPGA 自研 RTL（`hdl_source/` 顶层）| 29 | ~20,500 |
| ├─ 其中 ISP 核心 `isp/isp_top.v` | 1 | 3,389（13 个模块）|
| └─ 其余含加密 HDMI 核、Logo ROM、字模库 | 28 | 其余 |
| 底盘应用层（`car/project/code/`）| 14 | 2,042 |
| 底盘启动/中断（`car/project/user/`）| 4 | 1,396 |
| 上位机 Python（`host/`）| 6 | 1,856 |
| 文档 Markdown（`docs/`）| 5 | 1,445 |

**答辩时说工作量，用"FPGA 自研 RTL 约 2 万行 + 底盘 3400 行 + 上位机 1900 行"**，
不要报 17 MB（里面大部分是厂商文件）。

### 1.3 根目录还有这些文件

```
├── README.md      项目总说明（对外，评委第一眼看的）
├── AGENTS.md      开发规范（编码/行尾/单变量/阶段标注七条硬规则）
├── CHANGELOG.md   版本变更记录
├── NOTICE.md      第三方 IP 版权声明（用了厂商代码必须声明）
├── LICENSE        MIT（仅限团队原创部分）
├── .gitignore     忽略规则
└── 24.2.v / 25.2.v / lians.v / test.v
                   ★ **决赛独立赛题模块**（4 个，与主工程并行交付）
                     game_count / traffic_button_ctrl / pulse_cnt / serial_lock
                     → 详见第 13 节
```

---

## 2. `fpga/` —— FPGA 工程

```
fpga/
├── bit/           构建产物：3 个 bit 文件（正式 + 压缩版）
├── docs/          构建与演示记录
│   ├── DEMO_GUIDE.md              演示步骤
│   ├── OPERATION_LOG.md           上板操作记录
│   ├── VIDEO_SCRIPT_RUBRIC_3MIN.md 3 分钟视频脚本
│   └── WORK_LOG.md                工作日志
├── reports/       最终报告：final_area.rpt / final_timing.rpt / route.qor
├── tools/         辅助脚本
│   ├── edge_compare.py            边缘检测结果对比
│   └── edge_rtl_model.py          边缘检测的 Python 参考模型
└── project/       ★ 工程本体
    ├── td_project/          TD 工程文件（见第 4 节）
    └── user_source/         ★ 所有源码（见第 3 节）
```

**注意**：`bit/` 里的 .bit 是**旧的**，重新构建后产物在
`td_project/camera_to_dsi_display_Runs/phy_1/camera_to_dsi_display.bit`。

---

## 3. `fpga/project/user_source/` —— 所有源码

### 3.1 三个子目录的分工

| 目录 | 内容 | 能改吗 |
|---|---|---|
| `hdl_source/` | **Verilog 源码**（128 个 .v）| ✅ 主要改这里 |
| `ip_source/` | TD 生成的 IP（PLL / FIFO / 除法器）| ❌ 用 IP 工具重新生成 |
| `constraints_source/` | 引脚约束 `pin.adc` | ⚠ 改引脚才动 |

### 3.2 `hdl_source/` 顶层的 33 个文件，按功能分组

**A. 系统集成（你改得最多）**

| 文件 | 行数 | 作用 |
|---|---|---|
| `design_top_wrapper.v` | ~1236 | **顶层**：接所有子系统 + 模式状态机 + 所有 CDC 同步器 |
| `isp/isp_top.v` | ~3400 | **ISP 核心**：13 个模块在同一个文件里（见 3.3）|
| `awb.v` | ~820 | 自动白平衡（共用除法器）|
| `signal_delay.v` | 131 | AWB 内部的行延时与时序再生 |

**B. 采集链路**

| 文件 | 作用 |
|---|---|
| `csi_unpacket.v` / `raw10_unpacket.v` | 单 lane 版本（**未使用**，实际用 `isp/` 里的 2lane 版）|
| `mipi_dphy_rx/` | MIPI D-PHY 接收（厂商，8 个文件，别动）|

**C. 存储与跨时钟**

| 文件 | 作用 |
|---|---|
| `video_in.v` | **写 DDR**：240 字/行突发，4 帧缓冲轮转 |
| `video_out.v` | **读 DDR**：同样突发，读指针 = 写指针 + 2 帧 |
| `mc_to_user_interface.v` | DDR 用户接口 FIFO 包装 |
| `data_96bit_to_128bit.v` | 送 DDR 前 96→128 位宽打包（4 拍出 3 字）|
| `ph1p35_ddr/` | DDR 控制器 IP（**厂商，50 个文件，绝对别动**）|

**D. 显示链路**

| 文件 | 作用 |
|---|---|
| `hdmi_mixer.v` | ★ 显示合成：画面 + Logo + OSD 叠加（2066 行）|
| `hdmi_tx.v` | HDMI 发送（并串、控制包）|
| `hdmi_phy_warpper.v` / `lane_lvds_10_1.v` | HDML PHY（厂商）|
| `hdmi_1_4b_transmitter_core_wrapper.enc.v` | **加密**的 HDMI 发送核（328 KB，别动）|
| `anlogic_logo_rom.v` | Logo ROM（287 KB，由图片生成）|
| `osd_char_lib.v` | 字模库（39 KB）|
| `vtc/` | 视频时序发生器（720p60 的 hsync/vsync/DE）|

**E. 网络**

| 文件 | 作用 |
|---|---|
| `eth/eth_host.v` | ★ 以太网业务层：UDP 收发、模式命令、调参字 |
| `eth/uiudp_stack/` | UDP 协议栈（**厂商，28 个文件**）|

**F. 摄像头配置**

| 文件 | 作用 |
|---|---|
| `uics500_cfg/` | 7 个文件：I²C 配置总控 + 116 项寄存器表 + AE 寄存器 + 增益表 |

**G. 人机接口（队友写的）**

| 文件 | 作用 |
|---|---|
| `key_remove_shakes.v` | 按键消抖 |
| `status_seg8.v` | 数码管状态显示 |
| `color_buzzer_alert.v` | 蜂鸣器告警（连续 6 帧唯一颜色才确认）|
| `uart_pkt_tx.v` | 8 字节帧发送给底盘 |

**H. 未使用的参考设计**（综合会剪掉，不占面积）

`auto_white_balance.v` `raw8_to_rgb888.v` `image_correction.v`
`video_cuttting.v` `mipi_rx_error_detect.v` `pll_hdmi.v` `ps_wrapper.v`
`I2S_receiver.v` `audio_arc_calculate.v`

### 3.3 `isp_top.v` —— 13 个模块的位置（改代码查这张表）

| 行号 | 内容 |
|---|---|
| L1 | `module isp_top`（顶层端口）|
| L104 | `aec_stats_96` 实例（AE 统计）|
| L138 | `u_awb` 实例（白平衡）|
| L189 | `u_gamma_96` 实例 |
| L215 | `u_radial` 实例（色阴影，**在 AWB 之前**）|
| L286 | `u_detect` 实例（判色）|
| L527 | `module gamma_96` |
| L543 | `function gam8`（四段 Gamma）|
| L601 | `function sat8`（饱和度 + 双向钳位）|
| L651 | `module aec_stats_96` |
| L765 | `module color_detect_96` |
| **L905** | **`MARGIN_FLOOR = 8`（绝对下限，改这里）** |
| **L907** | **`function color_margin`（比例门限，改这里）** |
| **L921 / 930 / 939** | **`is_red` / `is_green` / `is_blue`（四条判据）** |
| L964 | 4:1 水平平均（`rav/gav/bav`）|
| L987 | 判色输出 + 削顶保护 `~clip_two` |
| L1074 | `BYPASS_VMED`（垂直中值开关，1 = 旁路）|
| L1181 | `module color_box_96`（旧分块跟踪器，**未使用**）|
| L1652 | `module classify_overlay_96`（染色视图，**已不实例化**）|
| L1761 | `module box_overlay_96`（画框）|
| L1952 | `module color_box_ccl_96`（★ 连通域跟踪）|
| L2457 | `module color_box_hold_96`（轨迹保持）|
| L2535 | `module edge_detect_96`（Sobel）|
| L2854 | `module cartoon_effect_96` |
| L2955 | `module motion_detect_96` |
| L3252 | `module radial_tint_96`（★ 色阴影）|
| L3308 / 3324 / 3340 | `f_sr` / `f_sg` / `f_sb`（**三张系数表**）|
| L3361 | `function f_adj`（系数应用 + 饱和）|

---

## 4. `fpga/project/td_project/` —— TD 工程文件

| 文件 | 作用 | 能改吗 |
|---|---|---|
| `camera_to_dsi_display.al` | ★ **工程定义**：源文件清单、分组、目标器件 | ⚠ **TD 每次 Run 都会重写**，见下 |
| `camera_to_dsi_display.sdc` | ★ 时序约束（时钟、CDC 例外）| ✅ 可改 |
| `StratFlow.tcl` | 可编辑的流程脚本（含 pr_strategy 策略实测记录）| ✅ |
| `OptFlow.tcl` | 另一份流程脚本（`BuildFinal.tcl` 引用它）| ✅ |
| `BuildFinal.tcl` | 命令行全流程入口 | ✅ |
| `.lock.f` | TD 的锁文件 | ❌ |

### ⚠ 最重要的一条：`.al` 会被覆盖

TD **每次点 Run 都会用内存里的工程状态重写 `.al`**。所以：

- 在磁盘上改 `.al` 加源文件 → **会被冲掉**
- 新增 `.v` 文件必须走 **GUI 的 Add File**，或者改完立刻**关掉工程再重开**
- Verilog 文件必须放在 `<System_Verilog>` 分组里，否则**计数正确但不参与综合**

这个坑我们踩了两次（报 `HDL-8007 black box`）。

### 构建产物在哪

```
td_project/camera_to_dsi_display_Runs/
├── syn_1/                    综合产物
│   ├── run.log               ★ 综合日志（查 elaborate module / SYN 告警）
│   ├── camera_to_dsi_display_gate.db
│   └── camera_to_dsi_display_gate.area   ★ GATE 阶段面积报告
├── phy_1/                    布局布线产物
│   ├── camera_to_dsi_display.bit         ★ 最终 bit 文件
│   ├── route_flow.status                 ★ 时序结果（Setup/Hold WNS）
│   └── camera_to_dsi_display_phy.area    ★ ROUTE 阶段面积报告
└── best_result/              TD 自动存的"最好结果"副本
```

**报告阶段不能混用**：GATE 的 slice 数和 ROUTE 的不一样，引用时必须说清是哪个阶段。

---

## 5. `car/` —— 底盘控制

```
car/
└── project/
    ├── code/         应用层（14 个 .c/.h）
    │   ├── Control.c        ★ 控制主逻辑：Set_Car_Speed / Get_Location / pit_handler
    │   ├── Pid.c            ★ 8 个 PID 环（位置式 + 增量式）
    │   ├── Motor.c          四轮 PWM + 方向（LF/RF/LB/RB）
    │   ├── Encoder.c        四路正交编码器
    │   ├── IMU.c            IMU660RA + 陀螺零偏标定
    │   ├── ColorTrack.c     ★ 收 FPGA 的 8 字节帧 + 颜色决策
    │   ├── Telemetry.c      无线遥测（20 ms 限速）
    │   ├── Wireless.c / RC.c / Eeprom.c / BAT.c / Buzzer.c
    │   └── mcar_comm.c      通信协议
    ├── iar/         IAR 工程（cyt4bb7.eww 双击打开）
    └── user/        启动与中断
        ├── main_cm7_0.c    ★ 主核：初始化 + 主循环
        ├── main_cm7_1.c    副核：初始化后待机
        ├── cm7_0_isr.c     ★ 中断：PIT 1ms → pit_handler()
        └── cm7_1_isr.c
```

**注意**：仓库**不含**逐飞 SDK（`libraries/`），要编译得先补上，见 `car/README.md`。

---

## 6. `host/` —— 上位机

| 文件 | 作用 |
|---|---|
| `server.py` | **网页版后端**：HTTP + UDP，提供 `/mode` `/tune` `/params` 接口 |
| `index.html` | **网页版前端**：实时显示三色偏差/宽度，含调参面板 |
| `app.py` | **桌面版**（Tkinter），功能与网页版类似 |
| `protocol.py` | ★ 协议编解码（0x01 模式 / 0x05 调参）|
| `car_link.py` | 串口连接小车 |
| `DESIGN.md` / `README.md` | 设计说明 |
| `启动上位机_网页版.bat` 等 | 一键启动脚本 |

**调参面板在哪**：`index.html` L905-909（亮度门槛 + 红/绿/蓝边距 + 应用按钮）。

---

## 7. `docs/` —— 文档

| 文件 | 内容 |
|---|---|
| `MODULES.md` | 161 个模块逐个说明（答辩用）|
| `答辩演示.pptx` | 34 页答辩 PPT |
| `COLOUR_SHADING_NOTES.md` | 色偏调查全过程记录（重要，别删）|
| `FINALS_OPT_PLAN.md` | 决赛优化计划 |
| `REF_IMAGE_PROCESSING.md` | 参考项目的图像处理研究 |

---

## 8. ★ "我要改 X，去哪改" 对照表

| 我想改… | 文件 : 行号 | 备注 |
|---|---|---|
| **判色的比例门限** | `isp_top.v:907` `color_margin` | 改完两处要同步：L907 和 L1668 |
| **判色的绝对下限** | `isp_top.v:905` `MARGIN_FLOOR` | 8 → 10/12 更严 |
| **绿判据的具体条件** | `isp_top.v:930` `is_green` | 四条判据都在这里 |
| **削顶保护的阈值** | `isp_top.v` `CLIP_LEVEL` | 250，与 AE 一致 |
| **4:1 平均要不要做** | `isp_top.v:964` | 去掉会变回每像素判色，逻辑 ×4 |
| **垂直中值开关** | `isp_top.v:1074` `BYPASS_VMED` | 1 = 旁路 |
| **色阴影系数表** | `isp_top.v:3308/3324/3340` | 三张表，单位 1/64 |
| **色阴影的椭圆形状** | `isp_top.v` `r2 = dx² + 3·dy²` | 3 是长宽比补偿 |
| **Gamma 曲线** | `isp_top.v:543` `gam8` | 四段折线，改斜率/折点 |
| **饱和度强度** | `isp_top.v:601` `sat8` | 现在是 `d>>2 + d>>3` = 37.5% |
| **AWB 统计门限** | `awb.v` `R+G+B < 720` | 滤过曝点 |
| **连通域面积门** | `isp_top.v:1952` 附近的 `AREA_TH` | 默认 300 |
| **每色跟踪条数** | `color_detect_96` 参数 `NTRK` | 默认 4，改 2 省约 500 LUT |
| **四角屏蔽范围** | `isp_top.v` `EDGE_MASK_X/Y` | 32 / 18，只挡四角 |
| **显示模式 / 按键** | `design_top_wrapper.v:632` | `S_display_mode` 计数器 |
| **OSD 文字 / Logo** | `hdmi_mixer.v` | 2066 行，显示合成 |
| **8 字节帧格式** | `uart_pkt_tx.v` + `ColorTrack.c` | 两边要同时改 |
| **调参字位域** | `design_top_wrapper.v` `S_tune_csi` + `eth_host.v:240` | 位域定义在两个文件 |
| **引脚分配** | `constraints_source/pin.adc` | 改完要重新跑 |
| **时序约束 / CDC 例外** | `td_project/camera_to_dsi_display.sdc` | 改这个会影响 WNS |

---

## 9. 别动的文件

| 类别 | 具体 | 原因 |
|---|---|---|
| **加密 IP** | `*.enc.v`（HDMI 发送核）| 加密，看不懂也改不了 |
| **厂商 IP** | `ph1p35_ddr/**`（50 文件）、`eth/uiudp_stack/**`（28 文件）、`mipi_dphy_rx/**` | 厂商提供，改了必坏 |
| **TD 生成的 IP** | `ip_source/**` | 用 IP 工具重新生成，不要手改 |
| **生成的大 ROM** | `anlogic_logo_rom.v`、`osd_char_lib.v` | 由图片/字模生成 |
| **备份文件** | `*.v.bak`（3 个）| 已 gitignore，不影响综合 |
| **构建产物** | `*_Runs/**` | 已 gitignore |

---

## 10. 提交规则

**该提交**：
```
fpga/project/user_source/hdl_source/**/*.v    （源码）
fpga/project/td_project/*.al  *.sdc  *.tcl    （工程与约束）
fpga/project/user_source/constraints_source/**（引脚）
car/project/code/**  car/project/user/**      （底盘代码）
host/**                                       （上位机）
docs/**  README.md  NOTICE.md  CHANGELOG.md
```

**不该提交**（`.gitignore` 已挡）：
```
*_Runs/         构建输出，几百 MB
*.bak           备份
__pycache__/    Python 缓存
.ref/           参考项目副本（有第三方版权）
_merge_src/     合并临时目录
```

---

## 11. 日常工作流（改 RTL 之后）

```
① 改 fpga/project/user_source/hdl_source/isp/isp_top.v
        ↓
② 同步到构建目录（路径不能有中文，TD 不认）
   Copy-Item 到 D:\FPGA_build\fpga\project\user_source\hdl_source\isp\isp_top.v
        ↓
③ TD 里跑 Synth（看 syn_1/run.log 有没有 ERROR）
        ↓
④ 跑 P&R（看 phy_1/route_flow.status 的 Setup/Hold WNS 是否为正）
        ↓
⑤ 取 phy_1/camera_to_dsi_display.bit 烧录
        ↓
⑥ 上板验证 → 若正常，把 bit 存档到 D:\FPGA_build\bitstream_archive\
```

**为什么要有 `D:\FPGA_build`**：TD 对中文路径支持很差，工程必须放在纯 ASCII 路径下。

---

## 12. 三个最容易搞错的地方

**① `.al` 是 TD 的所有物**
手工加文件会被覆盖。加文件用 GUI，或者改完立刻重开工程。

**② 报告分阶段**
`gate.area`（综合后）和 `phy.area`（布局布线后）的数字**不一样**，
引用时必须说清阶段。GATE 的 slice 通常比 ROUTE 高 3~8%。

**③ 源码≠板上固件**
源码比板上的 bitstream 新是常有的事。**要确认板上是什么版本，看
`phy_1/camera_to_dsi_display.bit` 的时间戳**，别假设源码就是板上的。

---

## 13. 决赛独立赛题模块（仓库根目录 4 个 .v）

这 4 个文件是**独立的赛题设计**，和主工程（相机→ISP→HDMI）**没有实例化关系**，
单独综合、单独验证、单独提交。主工程的 `.al` 里**不包含**它们，所以不影响
FPGA 资源（当前 89.88% 的占用不含这 4 个模块）。

### 13.1 总览

| 文件 | 模块 | 赛题 | 行数 |
|---|---|---|---|
| `24.2.v` | `game_count` | 游艺机计费控制 | 79 |
| `25.2.v` | `traffic_button_ctrl` | 交通灯 + 行人按键 | 71 |
| `lians.v` | `pulse_cnt` | 脉冲计数 | 48 |
| `test.v` | `serial_lock` | 串行密码锁 | 83 |

**结构自检结果（本次核对）**：四个文件 begin/end 全部配平，
module/endmodule 1:1，行尾统一 CRLF，无 `#延时` / `initial` / `$display`
等不可综合语句 —— **四个都能直接综合**。

### 13.2 `game_count` —— 游艺机计费（`24.2.v`）

```
输入：clk, rst_n, money[9:0], set, boost[1:0]
输出：remain[9:0], yellow, red
```

**四态机**：`IDLE → NORMAL → PLAY → TRIAL`

| 设计点 | 说明 |
|---|---|
| 投币与设定 | `money` 投币值，`set` 触发装载 |
| 加倍档位 | `boost[1:0]` 加倍系数 |
| 体验次数 | `trial_cnt` 记 0~4 分钟，`trial_done` 标记用完 |
| 告警 | `yellow` / `red` 两级剩余时间告警 |
| **特殊技巧** | `set` 在**时钟下降沿**采样（`negedge clk`），取周期中间最稳的时刻，避开按键抖动 |

**答辩要点**：为什么用下降沿采按键 —— 因为输入信号在时钟沿附近会跳变，
在周期中间采能避开建立/保持时间窗口。

### 13.3 `traffic_button_ctrl` —— 交通灯 + 行人按键（`25.2.v`）

```
输入：clk, rst_n, ped_btn
输出：main_light[1:0] (0绿 1黄 2红), ped_light[1:0] (0红 1绿)
```

| 设计点 | 说明 |
|---|---|
| 状态时长 | 红 10 拍、绿 10 拍、黄 3 拍（`RED_TIME=9` 等，计数 0~N）|
| 行人请求 | `ped_btn` 有效时切换行人灯 |
| **冷却机制** | `COOL_TIME=18`，行人按键后 18 拍内再按无效，防止连按 |
| 计数位宽 | `cnt` 5 位（最大 10），`cool` 5 位（最大 18）—— 刚好够，不多给 |

**答辩要点**：位宽是算出来的不是拍的 —— 最大计数值 18 需要 5 位（2⁵=32）。

### 13.4 `pulse_cnt` —— 脉冲计数（`lians.v`）

```
输入：i_clk, i_rst_n, i_pulse_en, i_pulse
输出：o_bina[2:0], o_ready
```

| 设计点 | 说明 |
|---|---|
| 边沿检测 | `en_rise = i_pulse_en & ~en_d`、`p_rise = i_pulse & ~pulse_d` |
| 使能 | `i_pulse_en` 上升沿开始一轮计数 |
| 完成标志 | `o_ready` 计数结束后拉高 |

**答辩要点**：为什么用边沿而不是电平 —— 电平会在一轮里被反复计数。

### 13.5 `serial_lock` —— 串行密码锁（`test.v`）

```
输入：clk, rst_n, key_val[3:0], key_valid, backspace, confirm
输出：unlock, alarm, retry_cnt[1:0], input_len[2:0]
```

| 设计点 | 说明 |
|---|---|
| 三态机 | `IDLE → OPEN → LOCK` |
| 输入缓冲 | `d0~d3` 四位，`len` 记当前长度 0~4 |
| 退格 | `backspace` 减长度 |
| 重试限制 | `retry` 剩余机会，用完置 `alarm` |
| 超时 | `cnt[6:0]` 倒计时 |

**答辩要点**：`len` 用 3 位（0~4）；`retry` 用 2 位；`cnt` 用 7 位 —— 位宽全部按最大值算。

### 13.6 四个题共同的设计风格

1. **全部单一 `posedge clk` 同步设计**（`24.2.v` 的按键采样用 `negedge` 是有意为之）
2. **异步复位 `negedge rst_n`**
3. **位宽按最大计数值精确给**，不多占
4. **纯 RTL，无 `initial`、无 `#延时`、无 `$display`** —— 可直接综合

### 13.7 建议（如果要让评委一眼看懂）

文件名叫 `24.2.v` / `25.2.v` / `22.2.v` 这种题号，评委会问"这是什么"。
建议重命名成有意义的名字（内容不变）：

```
24.2.v  → game_count.v
25.2.v  → traffic_light.v
lians.v → pulse_cnt.v
test.v  → serial_lock.v
```

重命名不影响代码，但**答辩时被打量的第一印象会好很多**。
