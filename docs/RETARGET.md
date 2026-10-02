# Mapping và cách retarget

## Mapping MHX

| Human channel | MHX target |
| --- | --- |
| Hips | `hip` khi tồn tại; nếu không dùng `root` |
| Spine / Chest / UpperChest | `spine` / `spine-1` / `chest-1` |
| Neck / Head | `neck` / `head` |
| Left/Right Shoulder | `clavicle.L` / `.R` |
| UpperArm | `upper_arm.fk.L` / `.R` |
| LowerArm | `forearm.fk.L` / `.R` |
| Hand | `hand.fk.L` / `.R` |
| UpperLeg | `thigh.fk.L` / `.R` |
| LowerLeg | `shin.fk.L` / `.R` |
| Foot / Toes | `foot.fk.L/R` / `toe.fk.L/R` |
| Thumb Proximal/Intermediate/Distal | `thumb.01/02/03.L/R` |
| Index / Middle / Ring / Little joints | `f_index/f_middle/f_ring/f_pinky.01/02/03.L/R` |
| Eyes / bend goals | Để trống trong preset MHX tự động |

Required channels là hips, spine, head, hai upper/lower arm, hand,
upper/lower leg và foot. Bone optional chỉ map khi có. Modern được ưu tiên
`hip` nếu rig có cả `hip` và `root`. Vị trí chỉ copy trên hips; các kênh được map
copy rotation. Bốn flag IK của preset Marionette đều tắt.

## Mapping Mixamo

Nhận suffix naming chuẩn như `Hips`, `Spine`, `Spine1`, `Spine2`, `LeftArm`,
`LeftForeArm`, `LeftHand`, `LeftUpLeg`, `LeftLeg`, `LeftFoot`, `LeftToeBase` và
phía Right. Fingers dùng `Left/RightHandThumb/Index/Middle/Ring/Pinky1/2/3`.
Tên được tách bằng dấu `:` cuối cùng để hỗ trợ namespace. Nếu nhiều bone có
cùng suffix trong các namespace khác nhau, channel được để trống; required
channel mơ hồ khiến tạo preset thất bại.

## FK preparation chính xác

`operators/mhx.py` chỉ sửa property tồn tại, giữ kiểu IDProperty ban đầu:

| Property | Giá trị FK |
| --- | --- |
| `MhaSpineControl`, `MhaNeckControl` | False |
| `MhaSpineIk` | 0.0 |
| `MhaLimitsOn` | False |
| `MhaFingerControl_L/R` | False |
| `MhaArmIk_L/R`, `MhaLegIk_L/R` | 0.0 |
| `MhaFingerIk_L/R` | False, chuyển về kiểu property hiện có khi gán |
| `MhaForearmFollow_L/R` | False |

Ngoài bảng này, mute `LIMIT_ROTATION` trên các bone tự động map MHX. Hiện
collection `FK Arm Left`, `FK Arm Right`, `FK Leg Left`, `FK Leg Right` khi có.
Không xóa IK controls, không snap lại control IK và không tạo IK animation.

Retarget offline kiểm tra property trước khi chạy. Output ghi constant curve
cho các property trong bảng đang tồn tại để giữ FK khi playback. Curve này
không tự bị xóa khi người dùng chuyển switch thủ công. Muốn chỉnh toàn clip
bằng IK cần workflow bake/snap FK → IK riêng.

## Thuật toán offline

1. Kiểm tra source/target khác nhau, active Action source, FK preset, mapping,
   NLA, live connection, active target constraints và scale.
2. Lấy integer frame range: `ceil(first)` tới `floor(last)`, sampling mỗi frame.
3. Tỉ lệ root displacement là tổng chiều dài left upper/lower leg target chia
   source, có tính world scale. Đây không phải bộ giải contact của bàn chân.
4. Lấy hip source tại frame đầu Action làm mốc. Root movement được xoay theo
   alignment armature và nhân tỉ lệ, cộng vào hip rest position target. Không
   cộng độ cao đứng ban đầu source vào target.
5. Với target MHX, hiệu chỉnh reference upper arm, forearm và hand bằng shortest
   swing từ hướng rest target sang hướng rest source đã align. Reference
   quaternion giữ roll target. Reference finger nhận swing của hand tương ứng.
6. Motion rotation source được đo so với source rest orientation trong world
   space; áp rotation delta lên target reference đã hiệu chỉnh.
7. Tạo bản sao object và armature data MHX để sampling. Xóa active Action trên
   proxy, remap driver ID và self-target constraints sang proxy. Rig thật không
   bị đặt pose thử trong vòng sampling.
8. Giải torso trước limbs/fingers theo thứ tự human mapping, vì một số helper
   constraint MHX phụ thuộc control có depth sâu hơn trong hierarchy vật lý.
   Với parent đã map dùng pose vừa giải; với parent helper, cập nhật Blender
   và đọc matrix đã được đánh giá. Đây là lý do không thể chỉ copy local Euler.
9. Convert desired matrix sang local basis bằng `Bone.convert_local_to_pose`,
   giữ quaternion continuity. Root có location curve; bone khác chỉ rotation.
10. Dọn proxy; tạo Action slot/layer/strip/channel bag và ghi keyframe bulk.
    Bone output dùng quaternion, scale 1; interpolation rotation/location linear.
    Action target cũ có fake user trước khi gán output. Khôi phục frame ban đầu.

## Preservation và giới hạn

- Không viết lại Action source; frame sampling được khôi phục khi kết thúc.
- Output thay active Action target; giữ Action cũ không đồng nghĩa tự khôi phục
  mọi setting đã thay bởi thao tác Set MHX to FK.
- Proxy được dọn ở nhánh thành công và lỗi sampling. Self references được remap;
  rig tùy chỉnh có dependency ngoài armature chưa được kiểm tra đầy đủ.
- Rest/reference source phải phù hợp naming và tư thế Marionette/Mixamo.
- Saved preset T-pose dành cho workflow live, không điều khiển calibration offline.
- Không ground-lock, sửa mocap jitter, bake IK toàn clip hoặc tạo contact constraints.
- Mặc dù mapping optional có fingers, source thiếu finger channel sẽ không tạo
  finger animation tương ứng.

## File đã thay đổi so với bản Mixamo nền

- `mapping.py`: resolver MHX modern/legacy.
- `operators/preset_operators.py`: Add MHX Preset, validation và workflow Save.
- `operators/mhx.py`: detection, kiểm tra/chuẩn bị FK và error chi tiết.
- `operators/local_retarget.py`: hỗ trợ MHX, root anchor, reference arms/fingers,
  proxy evaluation, Action output.
- `operators/client_operators.py`: kiểm tra trạng thái MHX FK trước live connect
  khi dùng preset FK.
- `operators/__init__.py`, `__init__.py`: import/reload/register operator mới.
- `ui.py`: các nút MHX, thông tin FK và revision 2.
- `properties.py`: Output Action trống mặc định để tự đặt tên theo source.
