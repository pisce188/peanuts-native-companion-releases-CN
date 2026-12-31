# Echoes of Wisdom companion 源码（1.0.3）

本目录是《塞尔达传说 智慧的再现》双屏 companion 的源码，版本 1.0.3（与官方发布版同号）。

## 来源与许可

- 上游：https://github.com/igawa6/eden-duo-companions （GPL-3.0-or-later，基线 `fecba2e`）
- 本目录只保留 Echoes companion 编译与打包所需的 `native/`、`tools/echoes-of-wisdom/`、
  `tools/build_dualscreen_package.py`、`tools/compact_zip.py`、`packages/EchoesOfWisdom/`。
- `packages/EchoesOfWisdom/dualscreen/manifest.json` 使用 1.0.3 发布版（与设备实测一致）。

## 相对上游的修改

1. `native/modules/echoes_font_reader.h/.cpp`
   - 新增 `ReadSysfontFonts`：通过宿主的 `sysfont:` 源读取固件字体并校验。
   - 固件字体末尾的 4 字节对齐零填充裁剪到 SFNT 表范围后再做精确尺寸/checksum 校验；
     非零尾随字节仍然拒绝。
2. `native/modules/echoes_module.cpp`
   - `ReadNativeFonts` 失败时回退到 `sysfont:` 固件字体（修复下屏停在等待页）。
   - companion 固定使用简体中文：强制读取 `regionCN/CNzh` 的游戏消息并加载固件简中字体；
     若游戏 RomFS 没有中文资源则保持游戏原语言。
   - 地图“重置”按钮汉化为“重置”。
3. `native/modules/echoes_font_reader_test.cpp`
   - 新增 `sysfont` 回退单测（简/繁/韩/英、缺字体、错误 family、checksum 损坏、空回调、
     零填充裁剪、非零尾随字节拒绝）。

## 构建

需要 Eden Duo SDK（`EDEN_SOURCE_ROOT`，含 `src/core/mods/` 头文件与
`externals/bc_decoder`）以及 Android NDK r28c（`28.2.13676358`）。步骤与上游
`tools/echoes-of-wisdom/build_modules.sh` 相同：

```sh
# Linux x86_64 模块
cmake -S native/modules -B build-linux -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF \
  -DEDEN_SOURCE_ROOT=/path/to/eden-duo
cmake --build build-linux --target dsmod-echoes -j4
# 产物：build-linux/01008CF01BAAC000.so

# Android arm64-v8a 模块
cmake -S native/modules -B build-android -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF \
  -DCMAKE_TOOLCHAIN_FILE=/path/to/android-ndk-r28c/build/cmake/android.toolchain.cmake \
  -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-24 -DANDROID_STL=c++_static \
  -DEDEN_SOURCE_ROOT=/path/to/eden-duo
cmake --build build-android --target dsmod-echoes -j4
# 产物：build-android/01008CF01BAAC000.so

# 两个模块均需 llvm-strip --strip-all
```

打包（版本 1.0.3，模块由 `--module` 传入）：

```sh
python3 tools/build_dualscreen_package.py --package packages/EchoesOfWisdom \
  --output dist --version 1.0.3 \
  --module android-arm64-v8a=/path/to/android.so \
  --module linux-x86_64=/path/to/linux.so \
  --build-id 9F221E1AFA65BA5443E955158AB97DA871E5E41F000000000000000000000000
python3 tools/compact_zip.py dist/01008CF01BAAC000.dsmod.zip
```

## 说明

- companion 的界面文字主要来自游戏自带的本地化消息（`regionCN/CNzh` 的中文）；
  本仓库只汉化了 companion 自身硬编码的英文标签，并在游戏语言不是中文时也固定使用中文。
- 不包含任何游戏本体、密钥或存档。
