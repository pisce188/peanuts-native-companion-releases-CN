# The Binding of Isaac companion 源码（1.0.3）

本目录是《以撒的结合：胎衣+》（The Binding of Isaac: Afterbirth+，含 Repentance DLC，
Title ID `010021C000B6A000`）双屏 companion 的源码，版本 1.0.3（与官方发布版同号）。
对应游戏更新 1.7.9b（构建 `B6E5BDB9DC12E1D1A25CBFDA17F4BE24B4754EF5000000000000000000000000`）。

## 来源与许可

- 上游：https://github.com/igawa6/eden-duo-companions （GPL-3.0-or-later）
- 本目录保留该 companion 编译与打包所需的 `native/modules/010021C000B6A000.cpp` 与
  `isaac_*.{cpp,h,inc}`、`packages/BindingOfIsaac/`、`tools/build_dualscreen_package.py`、
  `tools/compact_zip.py`。其余 `native/` 与 `tools/` 是其他 companion 的源码/工具。

## 相对上游的修改

1. 简体中文游戏文本
   - `native/modules/010021C000B6A000.cpp`：把游戏文本加载的语言从 `Lang::En` 改为
     `Lang::Zh`，读取游戏自带的简体中文文本表；英文版包仍为 `Lang::En`。
2. 中文界面
   - 包内新增 `dualscreen/isaac_cjk.mfnt`、`dualscreen/isaac_cjk.png`（Noto Sans SC 图集）及
     `dualscreen/OFL-NotoSansSC.txt`；manifest 的 `font` / `font_atlas` 指向它们。
   - 页面为 4:3（1440×1080），窄屏（1240×1080）由 `canvas_alt` 提供；界面文字为简体中文。
   - manifest 是上游 `gen_manifest.py` 的生成结果，本目录保存生成后的版本；生成器不在本仓库内。
3. 左上角标题栏重叠
   - `packages/BindingOfIsaac/dualscreen/manifest.json`：楼层名 `floor.name` 的 `text_scale`
     16 → 14；时间行 `时间：` / `time.text` 的 `text_scale` 12 → 10、位置下移 8px，时间值
     的 `x` 从 122 → 207（描边层同步）。地图、道具、房间三页均已修改。
   - 注意：manifest 是上游生成器的输出；若重新运行生成器，需重新应用以上三处修改。
4. 包内 `manifest.module.libraries` 为本仓库 1.0.3 中文版实际模块的 SHA-256。

## 构建

需要 Eden Duo 源码（只用 `src/core/mods/` 下的 ABI 头）、CMake + Ninja、NDK r28c（Android）。

```sh
# 模块：CMake 目标 dsmod-isaac
cmake -S native/modules -B build-isaac-android -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF \
  -DCMAKE_TOOLCHAIN_FILE=/path/to/android-ndk-r28c/build/cmake/android.toolchain.cmake \
  -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-24 -DANDROID_STL=c++_static \
  -DCMAKE_CXX_COMPILER=/path/to/android-ndk-r28c/toolchains/llvm/prebuilt/linux-x86_64/bin/clang++ \
  -DEDEN_SOURCE_ROOT=/path/to/eden-duo -DEDEN_CPM_CACHE=/path/to/eden-cpm
cmake --build build-isaac-android --target dsmod-isaac
# Linux 模块用同一份源码与 g++ 构建 dsmod-isaac；产物用 llvm-strip --strip-all 去符号。

# 打包（版本 1.0.3，min_runtime 18，ABI 1）
python3 tools/build_dualscreen_package.py --package packages/BindingOfIsaac \
  --version 1.0.3 --min-runtime 18 --abi 1 \
  --build-id B6E5BDB9DC12E1D1A25CBFDA17F4BE24B4754EF5000000000000000000000000 \
  --module android-arm64-v8a=build-isaac-android/010021C000B6A000.so \
  --module linux-x86_64=build-isaac-linux/010021C000B6A000.so
python3 tools/compact_zip.py <输出的 010021C000B6A000.dsmod.zip>
```

## 测试

```sh
cmake -S native/modules -B build-isaac-test -G Ninja -DBUILD_TESTING=ON \
  -DEDEN_SOURCE_ROOT=/path/to/eden-duo -DEDEN_CPM_CACHE=/path/to/eden-cpm
cmake --build build-isaac-test --target dsmod-isaac-anm2 dsmod-isaac-reader
ctest --test-dir build-isaac-test -R "dsmod-isaac"
```

- `dsmod-isaac-anm2` 是纯合成的动画坐标测试。
- `dsmod-isaac-reader` 需要自己游戏里的 `AfterbirthPlus.nro`、`Repentance.nro`（或合并的
  `ISAAC_ROMFS`）与包目录里的 `eid_*.dat`；缺少时可用 `-DISAAC_FIXTURES_OPTIONAL=ON` 标记为 Skipped。

## 说明

- 不包含任何游戏本体、密钥或存档；图片、文本与游戏数据都在运行时从玩家自己的游戏读取。
- 游戏内没有道具时，道具页/房间页为空是正常现象（原版也如此）。
