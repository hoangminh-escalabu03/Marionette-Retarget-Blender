# Chạy kiểm tra

Các test Blender dùng `--factory-startup` trong phiên nền riêng. Không chạy
script kiểm tra trong scene đang chỉnh sửa của bạn. Scene/asset test không được
bundle. Test patch preset storage để không ghi preset cá nhân.

## Smoke test và đối chiếu BVH

PowerShell, từ repository root:

```powershell
$blenderExe = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
& $blenderExe --background --factory-startup --python tests/test_mhx.py -- --bvh-dir 'C:\path\retarget_bvh-version_5_2_0'
```

BVH directory cần có `known_rigs/mhx.json` và `known_rigs/mhx2.json`.
Test tạo armature tổng hợp trong bộ nhớ; đối chiếu mọi entry MHX với các bảng
đó, kiểm tra flags copy position, đăng ký, FK preparation, Add/Save/Cancel,
tên preset duy nhất, root displacement và giữ Action source. Test không lưu `.blend`.

## Kiểm tra scene thật

Fixture cần có armature `Skeleton` với active Action và `Genesis 9_MHX` cùng
mesh/rig deform liên kết đúng. Đây là tên của fixture cá nhân đã kiểm tra;
nếu dùng scene khác, chỉnh lookup tương ứng trong test. Source phải dùng naming
Mixamo. Ví dụ:

```powershell
& $blenderExe --background --factory-startup 'C:\fixtures\Animation Nefer.blend' --python tests/test_mhx_scene.py -- --quick
& $blenderExe --background --factory-startup 'C:\fixtures\Animation Nefer.blend' --python tests/test_mhx_scene.py
```

`--quick` dùng frame 1–3. Test đầy đủ retarget toàn active Action và kiểm tra
frame 1, 100, 300, 586; các frame này cố định cho fixture 586 frame. Test loại
mesh khỏi phiên nền để kiểm tra skeleton nhanh hơn, **không lưu scene đó**.
Hướng arm/forearm/hand source và target được so sánh độc lập; hip frame đầu
phải khớp vị trí rest target. Source Action object phải được giữ.

## Render mesh và xuất scene kết quả riêng

```powershell
& $blenderExe --background --factory-startup 'C:\fixtures\Animation Nefer.blend' --python tests/verify_mhx_fix.py
```

Test này giữ mesh, retarget toàn clip, kiểm tra frame 1, 42, 181, 586 và kiểm tra
armature proxy đã được dọn. Nó tạo:

- `test-output/Animation Nefer-MHX-fixed.blend`: bản copy trước khi thêm camera render.
- `test-output/mhx-verification/frame-1.png`, `frame-42.png`, `frame-181.png`.

Không ghi đè input `.blend`. Output được `.gitignore` để không đưa asset cá nhân
lên GitHub. Renderer dùng Workbench để xem hình dáng, không nhằm làm render cuối.

## Tiêu chí và phạm vi kết quả

- Hip frame 1 lệch dưới `0.0001` đơn vị armature so với rest hip target.
- Hướng arm/forearm/hand lệch dưới `0.002` radian tại frame lấy mẫu.
- Kiểm tra bằng mắt: nhân vật không cộng thêm chiều cao mocap, tay và fingers
  không giữ hướng A-pose sai sau calibration, mesh không xoắn như revision 1.
- Đã thực hiện trên Blender 5.2.2 LTS, clip 586 frame, 52 control được chuyển.
- Không kiểm tra hết mọi frame bằng mắt, mọi model hoặc mọi phiên bản Blender.
- Không có test live Marionette hoặc bake FK → IK toàn clip.

## Tạo lại ZIP

```powershell
python tools/build_release.py
```

Dùng Python standard library, không cần package ngoài. Output nằm trong `dist/`.
ZIP có `marionette/__init__.py` trực tiếp dưới module root, không có `.blend`,
cache Python, preset cá nhân, tests hoặc addon BVH.
