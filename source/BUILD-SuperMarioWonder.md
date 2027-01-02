# Super Mario Bros. Wonder companion 源码（1.0.3）

本目录是《超级马力欧兄弟 惊奇》双屏 companion 的源码，版本 1.0.3（与官方发布版同号）。

## 来源与许可

- 上游：https://github.com/igawa6/eden-duo-companions （GPL-3.0-or-later）
- 本目录保留该 companion 编译与打包所需的 `native/modules/`（`010015100B514000.cpp` 与
  `wonder_*.cpp/.h`）、`tools/wonder/`、`tools/wide_layout/`、
  `tools/build_dualscreen_package.py`、`tools/compact_zip.py`、`packages/SuperMarioWonder/`。

## 相对上游的修改

1. 中文界面：`tools/wonder/zh_text.py` 把 `gen_manifest.py` 生成的英文页面文字、世界名、
   表格和两个后缀（` WONDER SEEDS` → ` 惊奇种子`、` THIS RUN` → ` 本关`）换成简体中文。
2. 中文字体：`packages/SuperMarioWonder/dualscreen/wonder_font.txt` 与 manifest 的
   `font_atlas` 改为 `FZRuiZHK_Cu:30`（`/Font/Font_CNzh.Nin_NX_NVN.bfarc.zs`）。
   `native/modules/wonder_font.cpp` 先读 `Font_CNzh`，并按 `wonder_cjk_codepoints.h`
   渲染中文字形；此前 1.0.3 包仍用拉丁字体 `Nin-SuperMarioBros.V2.0`，中文标签因此为空白。
3. 模块内文字：`010015100B514000.cpp` 的版本提示与关卡行改为中文
   （`关卡 004 • 主区域`）；`wonder_catalog.h` 的默认语言为 `CNzh`。

## 构建

需要 Eden Duo 源码（`src/core/mods/` 头文件）和 CMake + Ninja（Android 用 NDK r28c）。

```sh
python3 tools/wonder/gen_manifest.py     # 生成英文 manifest 与数据文件
python3 tools/wonder/zh_text.py          # 应用中文文字、后缀与中文字体配置

cmake -S native/modules -B build-wonder-linux -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF -DEDEN_SOURCE_ROOT=/path/to/eden-duo
cmake --build build-wonder-linux --target dsmod-wonder -j4

cmake -S native/modules -B build-wonder-android -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF \
  -DCMAKE_TOOLCHAIN_FILE=/path/to/android-ndk-r28c/build/cmake/android.toolchain.cmake \
  -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-24 -DANDROID_STL=c++_static \
  -DEDEN_SOURCE_ROOT=/path/to/eden-duo
cmake --build build-wonder-android --target dsmod-wonder -j4
# 两个模块均需 llvm-strip --strip-all
```

打包（版本 1.0.3）：

```sh
python3 tools/build_dualscreen_package.py --package packages/SuperMarioWonder \
  --output dist --version 1.0.3 --min-runtime 15 --abi 1 \
  --build-id FF773E90972D544EB79406EAA65396D53C43EFB9000000000000000000000000 \
  --build-id CD6E42AEE7934F4D8393CD43893AE25EDC83D338000000000000000000000000 \
  --build-id F91868B88F60D3D59009DB3389FDE314A6A32FCD000000000000000000000000 \
  --module android-arm64-v8a=/path/to/android.so \
  --module linux-x86_64=/path/to/linux.so
python3 tools/compact_zip.py dist/010015100B514000.dsmod.zip
```

## 说明

- 界面文字与字形来自玩家自己的游戏文件（中文版游戏字体与中文消息），包内不含游戏素材。
- 不包含任何游戏本体、密钥或存档。
