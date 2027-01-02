# Dave the Diver companion 源码（1.0.2）

本目录是《潜水员戴夫》双屏 companion 的源码，版本 1.0.2（与官方发布版同号）。

## 来源与许可

- 上游：https://github.com/igawa6/eden-duo-companions （GPL-3.0-or-later）
- 本目录只保留该 companion 编译与打包所需的 `native/modules/dtd/`、`tools/dtd/`、
  `tools/wide_layout/`、`tools/build_dualscreen_package.py`、`tools/compact_zip.py`、
  `packages/DaveTheDiver/`。其余 `native/` 与 `tools/echoes-of-wisdom/` 是 Echoes companion 的源码。

## 相对上游的修改

1. `native/modules/dtd/010097F018538000.cpp`
   - 任务页/潜水页的任务标题、条件文字、计数文字改为由模块按 UTF-8 发布
     （`t0..t2`、`c{i}_{j}`、`n{i}_{j}`）。
   - 原因：宿主把 manifest `string` 点读出的 Il2CppString 按 ASCII 转换，非 ASCII 一律变成 `?`；
     模块的 `publish_text` 在点之后写入同一份快照，会覆盖这些键，因此中文任务文字能正常显示。
2. `native/modules/dtd/dtd_module_test.cpp`
   - 新增中文任务文字的合成测试（UTF-8 → Il2CppString → 模块发布的 UTF-8 文本）。


## 1.0.2 后续修复（底部导航边框）

`packages/DaveTheDiver/dualscreen/manifest.json`：底部「潜水 / 寿司 / 应用」三个 9-slice 边框
（`scale_bind: k_x2`）的 `rect` 在 4:3 宽屏布局里没有跟随填充矩形缩放，选中时边框与按钮错位。
已按每个页面的填充矩形重算（边框 = 填充外扩 9 px，宽高按 2× 缩放折半），`rect_alt`（窄屏）保持原样。

## 构建

需要 `clang`、`lld`、`llvm-strip`、Python 3，以及 Eden Duo 源码（只用 `src/core/mods/` 下的 ABI 头）。

```sh
tools/dtd/make_package.sh /path/to/eden-duo
# -> dist/010097F018538000-DaveTheDiver-1.0.2.dsmod.zip
```

若本机 clang 不认识 `-Werror=unused-but-set-global`（较新的 GCC 选项，clang 19 会报错），
从 `tools/dtd/build_module.sh` 的 FLAGS 里删掉该选项即可，其余不变。

测试：

```sh
clang++ -std=c++17 -I /path/to/eden-duo/src native/modules/dtd/dtd_module_test.cpp -ldl -o /tmp/dtd_test
/tmp/dtd_test build-dtd/linux-x86_64/010097F018538000.so      # PASS
clang++ -std=c++17 -O1 -fno-builtin -I /path/to/eden-duo/src -I native/modules/dtd \
  native/modules/dtd/dtd_marker_test.cpp -o /tmp/dtd_marker_test
/tmp/dtd_marker_test                                         # 33 checks, 0 failures
```

## 说明

- 界面文字本身来自游戏自带的本地化文本（简体中文）；本仓库只修复模块对任务文字的读取/发布。
- 不包含任何游戏本体、密钥或存档。
