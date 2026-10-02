# Changelog

Các mục dưới đây là thay đổi của bản cộng đồng dựa trên Marionette 38.7.2.
`MHX fix 2` là nhãn revision của bản sửa, không phải phiên bản upstream mới.

## MHX fix 2 — 2026-10-02

### Sửa lỗi

- Lấy vị trí hip source tại frame đầu Action làm mốc displacement. Bản trước
  lấy source rest hip, làm cộng cả độ cao đứng ban đầu vào hip target.
- Hiệu chỉnh reference hướng upper arm, forearm và hand MHX từ A-pose sang
  hướng reference của source, giữ roll của bone target.
- Cho reference ngón tay đi theo hiệu chỉnh reference hand; tránh ngón tay
  giữ hướng A-pose khi bàn tay đã ở T-pose.
- Thông báo FK preparation liệt kê custom property vẫn sai thay vì chỉ yêu cầu
  người dùng bấm nút chung chung.
- Thêm nhãn `MHX retarget revision 2` trong giao diện.

### Kiểm tra

- Chuyển lại clip 586 frame tới 52 control của Genesis 9 MHX.
- Kiểm tra hip đầu clip và hướng tay tại frame 1, 42, 181, 586.
- Render/xem mesh tại frame 1, 42, 181; kiểm tra lại ngón tay sau sửa.
- Giữ Action source và dọn armature sampling tạm.

### Ảnh hưởng

- Phải retarget lại; Action tạo bằng bản cũ không được tự chỉnh sửa.
- Output vẫn là FK, chưa bổ sung bake toàn clip FK → IK.
- Mốc displacement đầu clip cũng áp dụng cho target Mixamo.

## MHX revision 1 — 2026-10-02

- Thêm mapping MHX modern/legacy theo bảng rig BVH 5.2.0.
- Thêm Add MHX Preset và Set MHX to FK, đăng ký operator/giao diện.
- Tính tỉ lệ chiều dài chân bằng bone đã map thay vì giả định target là Mixamo.
- Sampling trên bản sao armature, remap self-target constraints/driver references.
- Giải torso trước limbs và dùng parent transform được Blender đánh giá cho MHX helpers.
- Output Action giữ FK switches bằng constant curves.

Revision này có lỗi initial root height và reference A/T-pose. Kiểm tra công thức
rotation ban đầu không phát hiện hai lỗi đó; dùng fix 2 thay thế.

## Mixamo customization — bản nền của công việc này

- Thêm Add Mixamo Preset; map tên plain/namespaced và từ chối namespace mơ hồ.
- Thêm offline Retarget to New Action cho Blender 4.4+.
- Ghi bulk quaternion/location curves, continuity quaternion và linear interpolation.
- Giữ Action nguồn/Action target cũ; kiểm tra FK, NLA, constraint và scale.
