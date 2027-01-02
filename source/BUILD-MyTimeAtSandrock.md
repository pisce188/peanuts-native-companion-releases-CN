# My Time at Sandrock companion 源码（1.0.0-rc.2）

本目录是《沙石镇时光》双屏 companion 的源码，版本 1.0.0-rc.2（与官方发布版同号）。

## 来源与许可

- 上游：https://github.com/igawa6/eden-duo-companions （GPL-3.0-or-later）
- 本目录保留该 companion 编译与打包所需的 `native/modules/`（`0100B63016916000.cpp` 与
  `mtas_*.cpp/.h/.inc`、`chained_echoes_unity.*`、`acnh_tex.*` 等公共依赖）、
  `tools/my-time-at-sandrock/`、`tools/wide_layout/`、`tools/build_dualscreen_package.py`、
  `tools/compact_zip.py`、`packages/MyTimeAtSandrock/`。

## 相对上游的修改

1. 设置页开关文字：游戏文本表里 3847 和 3848 都是“开”（所以设置项永远显示“开”）；
   改用 9114（开）/ 9115（关），并把 9114/9115 加入 `mtas_ui.h` 的 `UiGameIds`。
2. 金币数量：当天页与背包页的金币标签加宽（`wrap_width` 220 / 150），金币图标左移，
   6 位以上带千分位的数量不再被截断成 `12,...`。
3. 地图背景：实时雾效贴图回读（texture readback）配置但尚未就绪时（例如角色站立不动、
   游戏不重绘雾效 RT），回退到存档/本次会话已探索的瓦片，不再只显示图标和空白羊皮纸；
   回读就绪后仍按实时雾效显示。`mtas_publish_test.cpp` 的对应断言已更新。

## 构建

需要 Eden Duo 源码（`src/core/mods/` 头文件）、CMake + Ninja；Android 用 NDK r28c。

```sh
cmake -S native/modules -B build-mtas-android -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF \
  -DCMAKE_TOOLCHAIN_FILE=/path/to/android-ndk-r28c/build/cmake/android.toolchain.cmake \
  -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-24 -DANDROID_STL=c++_static \
  -DCMAKE_CXX_COMPILER=/path/to/android-ndk-r28c/toolchains/llvm/prebuilt/linux-x86_64/bin/clang++ \
  -DEDEN_SOURCE_ROOT=/path/to/eden-duo -DEDEN_CPM_CACHE=/path/to/eden-cpm
cmake --build build-mtas-android --target dsmod-mtas -j4

cmake -S native/modules -B build-mtas-linux -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF \
  -DEDEN_SOURCE_ROOT=/path/to/eden-duo -DEDEN_CPM_CACHE=/path/to/eden-cpm
cmake --build build-mtas-linux --target dsmod-mtas -j4
# 两个模块均需 llvm-strip --strip-all
```

打包（版本 1.0.0-rc.2）：

```sh
python3 tools/build_dualscreen_package.py --package packages/MyTimeAtSandrock \
  --output dist --version 1.0.0-rc.2 --name "My Time at Sandrock dual screen" \
  --min-runtime 25 --abi 1 \
  --build-id B74DFD27FC9DA1B4E19D06E3D40DD37000000000000000000000000000000000 \
  --module android-arm64-v8a=/path/to/android.so \
  --module linux-x86_64=/path/to/linux.so
python3 tools/compact_zip.py dist/0100B63016916000.dsmod.zip
```

测试（无游戏文件）：

```sh
ctest --test-dir build-mtas-linux-test -R "dsmod-mtas-(publish|saved-map)"
# dsmod-mtas-publish、dsmod-mtas-saved-map 均通过
```

## 说明

- 界面文字、地图与图标来自玩家自己的游戏文件；包内不含游戏素材。
- `tools/my-time-at-sandrock/test_ui_labels.py` 中 4:3 布局相关的两项断言是上游既有问题
  （与本次修改无关）。
