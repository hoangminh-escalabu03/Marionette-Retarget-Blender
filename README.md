# Marionette for Blender — Mixamo & MHX Retarget

Bản sửa độc lập dựa trên **Marionette for Blender 38.7.2**, bổ sung preset Mixamo,
preset MHX và retarget Action ngay trong Blender. Bản hiện tại: **MHX fix 2**.
Đây là bản chỉnh sửa cộng đồng, không phải bản phát hành chính thức của Marionette
hoặc Diffeomorphic. Metadata `bl_info.version` vẫn giữ phiên bản nền `(38, 7, 2)`;
nhãn **MHX retarget revision 2** trong giao diện phân biệt bản sửa này.

## Tính năng

- **Add Mixamo Preset**: nhận tên bone không prefix hoặc namespace như `mixamorig:Hips`.
- **Add MHX Preset**: map bone điều khiển FK của MHX modern (`hip`) và legacy (`root`).
- **Set MHX to FK**: chuẩn bị rig cho điều khiển FK, có Undo.
- **Retarget to New Action**: chuyển Action đang hoạt động của source sang target,
  không cần kết nối ứng dụng Marionette.
- Hiệu chỉnh chênh lệch A-pose/T-pose của tay MHX và reference của ngón tay.
- Root motion lấy mốc tại frame đầu của Action, tránh cộng thừa độ cao mocap.
- Giữ Action nguồn; Action cũ của target được giữ bằng fake user khi gán kết quả.

## Yêu cầu và mức hỗ trợ

| Thành phần | Yêu cầu / tình trạng |
| --- | --- |
| Retarget offline | Blender **4.4 trở lên**, vì dùng Action slots/channel bags |
| Môi trường đã chạy kiểm tra | Blender **5.2.2 LTS** |
| Metadata addon nền | Blender 3.6; **không có nghĩa retarget offline chạy trên 3.6** |
| Source offline | Skeleton Marionette/Mixamo, bone theo naming Mixamo, active Action |
| Target Mixamo | Skeleton FK tiêu chuẩn, trước khi tạo Control Rig riêng |
| Target MHX | MHX FK controls; mapping modern/legacy đối chiếu BVH 5.2.0 |
| Rig MHX đã kiểm tra thực tế | `Genesis 9_MHX`, clip Marionette 586 frame |
| MHX legacy | Đã kiểm tra bảng mapping; chưa kiểm tra chuyển động trên rig legacy thật |
| Live streaming | Giữ workflow Marionette hiện có; chưa kiểm tra kết nối live cho bản MHX này |

## Cài đặt

1. Lưu preset riêng của bạn bằng chức năng Export trước khi thay addon.
2. Tải [ZIP cài đặt MHX fix 2](releases/marionette-38.7.2-mixamo-mhx-fix2.zip).
3. Trong Blender, mở **Edit → Preferences → Add-ons → Install from Disk**.
4. Cài ZIP, thay module Marionette cũ và bật addon. Khởi động lại Blender nếu
   phiên đang chạy vẫn giữ code cũ trong bộ nhớ.
5. Mở sidebar **N → Marionette**. Khi chọn MHX, phần retarget phải hiện
   **MHX retarget revision 2**.

ZIP mã nguồn của GitHub là gói repository; dùng ZIP ở thư mục `releases/` để cài addon.

## Retarget sang MHX

1. Chọn armature đã chuyển sang MHX làm **Control Rig**, ví dụ `Genesis 9_MHX`.
2. Bấm **Set MHX to FK**. Pose có thể thay đổi ở bước này; xem mục IK/FK bên dưới.
3. Bấm **Add MHX Preset**, kiểm tra mapping rồi **Save**.
4. Chọn preset **MHX FK** vừa lưu. Đổi Control Rig không tự đổi preset;
   preset Mixamo không dùng cho MHX.
5. Ở **Retarget in Blender**, chọn Skeleton nguồn trong trường **Source**.
   Skeleton phải có active Action, ví dụ clip đã nhập từ Marionette.
6. **Output Action** có thể để trống: addon đặt tên `<source action>_MHX`.
7. Bấm **Retarget to New Action**. Kết quả được gán cho target.
8. Kiểm tra frame đầu và vài frame giữa/cuối; với bản fix 2, phải retarget lại
   để thay Action lỗi được tạo bằng bản trước.

Retarget offline tự hiệu chỉnh reference tay MHX từ rest pose; không dùng T-pose
đã lưu trong preset. Với **live streaming**, cần đặt reference T-pose đúng trước
khi Save preset. Hai workflow này có cách lấy reference khác nhau.

## Retarget sang Mixamo

Chọn skeleton Mixamo tiêu chuẩn làm Control Rig → **Add Mixamo Preset** → Save →
chọn preset **Mixamo FK**. Chọn source có active Action rồi retarget như trên.
Không dùng rig đã có bone `Ctrl_` làm target offline. Có thể tạo Control Rig
Mixamo riêng sau khi chuyển clip để chỉnh sửa tiếp.

## IK/FK: addon thay đổi những gì?

**Chọn preset không tự đổi IK/FK.** Nút **Set MHX to FK** là thao tác riêng:

- Đặt IK tay/chân và spine IK về `0`.
- Tắt finger IK, forearm follow và combined spine/neck/finger controls.
- Tắt `MhaLimitsOn`, mute constraint `LIMIT_ROTATION` trên các control được map.
- Hiện các bone collection FK có tên MHX tiêu chuẩn, khi chúng tồn tại.
- Giữ kiểu dữ liệu của custom property hiện có, không xóa bone hoặc control IK.

Các giá trị cụ thể và ảnh hưởng được ghi trong [docs/RETARGET.md](docs/RETARGET.md).
Kết quả offline còn có curve constant giữ các thuộc tính FK cần thiết.

- Vừa chuẩn bị FK và chưa làm thêm thao tác: **Ctrl+Z** để khôi phục trạng thái trước.
- Đã retarget: bật IK về `1` không tự chuyển chuyển động sang các control IK.
  Cần bake/snap **FK → IK cho toàn clip** trước khi chỉnh bằng IK.
- Bản này **chưa có chức năng bake toàn clip về IK**. Snap tại một frame không
  thay thế bước bake cả clip; curve FK trong output cũng có thể ghi đè switch thủ công.

## Giới hạn và xử lý lỗi

- Chỉ hỗ trợ preset FK; không có contact-aware IK hoặc ổn định trượt chân.
- Mute NLA tracks đang hoạt động trên cả source và target; ngắt live connection
  trước khi chạy offline.
- Target mapping không được trùng bone và các bone được map không được còn
  constraint đang tác động. Addon không tự xóa constraint tùy chỉnh.
- Transform world của armature phải có scale dương, đồng đều; scale hoặc độ dài
  chân bằng 0 bị từ chối.
- Một số rig tùy chỉnh, dependency bên ngoài armature hoặc tên bone khác tiêu chuẩn
  có thể cần hiệu chỉnh mapping/rig riêng.

| Thông báo / biểu hiện | Cách xử lý |
| --- | --- |
| `Set MHX to FK first...` | Bấm Set MHX to FK; thông báo liệt kê property còn sai. Nếu lỗi tái xuất hiện khi đổi frame, kiểm tra curve switch trong Action đang hoạt động. |
| `Missing source/target bones` | Kiểm tra source naming, target và preset đúng loại rig. |
| `Active target constraint on ...` | Kiểm tra control được nêu; chuẩn bị FK hoặc xử lý constraint đó trước. |
| Nhân vật vẫn bị nâng/tay sai sau cập nhật | Xác nhận revision 2 và tạo Action mới; addon không tự sửa Action cũ. |
| Mesh không chuyển động theo MHX | Kiểm tra liên kết rig deform/MHX và Armature modifier; không đổi modifier tùy tiện vì MHX có thể điều khiển rig deform gốc. |

## Kiểm tra đã thực hiện

- Mapping MHX modern/legacy đối chiếu hai JSON rig của Diffeomorphic BVH 5.2.0.
- Đăng ký addon; tạo/lưu/hủy preset, tên preset duy nhất và giữ Action nguồn.
- Root motion tổng hợp: frame đầu neo về target; displacement các frame sau được giữ.
- Retarget clip **586 frame / 52 control** trên `Genesis 9_MHX`.
- Kiểm tra độc lập vị trí hip đầu clip và hướng tay source/target tại frame
  **1, 42, 181, 586**.
- Render và xem mesh thật tại frame **1, 42, 181**, bao gồm sửa reference ngón tay.

Kiểm tra góc bone của bản đầu chỉ kiểm tra công thức của chính implementation,
chưa phát hiện lỗi root height và A/T-pose. Bản fix 2 bổ sung kiểm tra hình học
và mesh như trên. Không coi kết quả này là chứng nhận cho mọi rig hoặc mọi clip.

Xem [docs/TESTING.md](docs/TESTING.md) để chạy lại kiểm tra. Scene DAZ, animation
fixture và render nhân vật không nằm trong repository này.

## Cấu trúc repository

```text
marionette/             Module addon cài vào Blender
docs/RETARGET.md         Mapping, thuật toán, thay đổi IK/FK và giới hạn
docs/TESTING.md          Lệnh test, fixture và tiêu chí kiểm tra
docs/GITHUB.md           Cách commit, push và tạo release
tests/                  Script kiểm tra Blender
tools/build_release.py  Tạo ZIP cài đặt bằng Python standard library
releases/               ZIP addon đã kiểm tra
CHANGELOG.md            Lịch sử Mixamo, MHX revision 1 và fix 2
THIRD_PARTY_NOTICES.md   Nguồn code và tình trạng thông tin giấy phép
```

## Đưa lên GitHub

Xem [docs/GITHUB.md](docs/GITHUB.md). Repository được chuẩn bị để bạn tự chọn
tên, remote và push; không có remote được gán sẵn hoặc commit được tạo tự động.

## Nguồn và giấy phép

Code nền ghi tác giả **Marionette ApS**. MHX mapping và hành vi FK được đối chiếu
với bản Diffeomorphic BVH 5.2.0 do người dùng cung cấp. Bản này không bundle
addon BVH, asset DAZ hoặc file `.blend` cá nhân.

Không tìm thấy file LICENSE/thông báo giấy phép trong bộ Marionette được cung cấp,
nên repository không tự gán MIT/GPL hay một giấy phép mới cho code nền.
Xem [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) để biết nguồn và những thông tin
cần bổ sung khi xác định được giấy phép upstream.
