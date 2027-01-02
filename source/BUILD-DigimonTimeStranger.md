# Digimon Story Time Stranger companion 源码（1.0.0）

本目录是《数码宝贝物语 时空异客》双屏 companion（Time Stranger Field Guide）的源码，
版本 1.0.0（与官方发布版同号），对应游戏 1.2.2 更新（构建 `135C83CDEA06AEC2`）。

## 来源与许可

- 上游：https://github.com/igawa6/eden-duo-companions （GPL-3.0-or-later）
- 原贡献者：TorchicIsla
- 本目录保留该 companion 编译与打包所需的 `native/modules/010062E01FE0C000*.{cpp,inc}`、
  `tools/digimon-time-stranger/`（含 `cjk/` 字体图集与 OFL 许可）、
  `tools/wide_layout/`、`tools/build_dualscreen_package.py`、`tools/compact_zip.py`、
  `packages/TimeStrangerFieldGuide/`。

## 相对上游的修改

1. 界面简体中文化
   - 包内自带 Noto Sans SC Medium 字体图集（`ui/cjk.mfnt`、`ui/cjk.png`）与 OFL 许可；
     manifest 的 `font` / `font_atlas` 指向它，替换模块原先只解拉丁字形的游戏字体。
   - `tools/digimon-time-stranger/zh_text.py` 在生成 manifest 时翻译界面标签、指南说明与
     文本模板；`layout_4x3.py` 把页面从 1240×1080 扩到 1440×1080 并放大字号。
   - 模块读取游戏文本时优先查 `patch_text11.nx64.mvgl` / `app_text11.nx64.mvgl` 的简体中文表，
     缺少对应行时回退英文（`native/modules/010062E01FE0C000.cpp`、`_data.inc`）。
2. 模块自己生成的文字改为中文（`010062E01FE0C000_data.inc`）
   - 价格、道具效果兜底、区域宝箱/野生数量、宝箱/数码宝贝页签、商店/宝箱来源、
     任务奖励、野生分布等固定文字。
   - 对应更新 `010062E01FE0C000_test.cpp` 与 `tools/digimon-time-stranger/check_gamedata.py`
     的期望值。
3. 不再显示占位符「-」
   - 道具页的可选文字（商店、宝箱区域、空行、更多、无获取方式）和数码宝贝页的
     「野生于 / 没有野生分布」在模块里显式发布空字符串，未命中时不再出现孤立的「-」。

## 构建

需要 Eden Duo 源码（只用 `src/core/mods/` 下的 ABI 头）、CMake + Ninja、NDK r28c（Android）、
Python 3 + Pillow + NumPy，以及自己游戏里的文本表。

```sh
# 1) 模块（示例：Android arm64-v8a）
cmake -S native/modules -B build-dsts-android -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF \
  -DCMAKE_TOOLCHAIN_FILE=/path/to/android-ndk-r28c/build/cmake/android.toolchain.cmake \
  -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-24 -DANDROID_STL=c++_static \
  -DCMAKE_CXX_COMPILER=/path/to/android-ndk-r28c/toolchains/llvm/prebuilt/linux-x86_64/bin/clang++ \
  -DEDEN_SOURCE_ROOT=/path/to/eden-duo -DEDEN_CPM_CACHE=/path/to/eden-cpm
cmake --build build-dsts-android --target dsmod-dsts
# Linux 模块用同一份源码与 -DCMAKE_CXX_COMPILER=g++ 构建 dsmod-dsts。
# 产物用 llvm-strip --strip-all 去符号。

# 2) 游戏文本（自己游戏 romfs 里的 app_text01.nx64.mvgl）
python3 tools/digimon-time-stranger/dump_text.py <romfs>/app_text01.nx64.mvgl -o text122.json

# 3) 包内容（manifest + 资源）
DSTS_TEXT_JSON=text122.json python3 tools/digimon-time-stranger/build_dsts_package.py \
  010062E01FE0C000 --package-dir packages/TimeStrangerFieldGuide

# 4) 把模块打进 .dsmod.zip（版本 1.0.0，min_runtime 19）
python3 tools/build_dualscreen_package.py --package packages/TimeStrangerFieldGuide \
  --version 1.0.0 --min-runtime 19 --abi 1 --build-id 135C83CDEA06AEC2 \
  --module android-arm64-v8a=build-dsts-android/010062E01FE0C000.so \
  --module linux-x86_64=build-dsts-linux/010062E01FE0C000.so
python3 tools/compact_zip.py dist/010062E01FE0C000.dsmod.zip
```

## 测试

```sh
cmake -S native/modules -B build-dsts-test -G Ninja -DBUILD_TESTING=ON \
  -DEDEN_SOURCE_ROOT=/path/to/eden-duo -DEDEN_CPM_CACHE=/path/to/eden-cpm
cmake --build build-dsts-test --target dsmod-dsts-test
ctest --test-dir build-dsts-test -R dsmod-dsts --output-on-failure
```

`dsmod-dsts` 是不依赖游戏文件的合成测试；`check_gamedata.py` 可用自己的游戏表核对模块的
数据层（用法见 `tools/digimon-time-stranger/README.md`）。

## 说明

- 不包含任何游戏本体、密钥或存档；图片、文本、道具和区域数据都在运行时从玩家自己的游戏读取。
- 图鉴 A–Z 索引仍按英文名首字母排列。
