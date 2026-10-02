# Chuẩn bị commit và push GitHub

Thư mục repository đã chứa source và tài liệu. Chưa tạo Git repository, commit
hay remote. Tạo repository trống trên tài khoản GitHub của bạn rồi chạy từ thư
mục `marionette-mhx-github`:

```powershell
git init
git branch -M main
git add .
git status
git commit -m "Add Mixamo and MHX FK retarget with root and A-pose calibration fixes"
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Thay `YOUR_USERNAME/YOUR_REPOSITORY` bằng remote thật. Nếu dùng repository đã
có lịch sử, copy nội dung gói này vào checkout đó và dùng workflow branch/commit
hiện có. Không chạy lại `git init` hoặc thêm `origin` nếu chúng đã tồn tại.

Trước commit, xem `git status`: source, docs, tests, tool build và release ZIP
là nội dung dự kiến. `.blend`, fixture, preset cá nhân và test-output đã bị ignore.

## Gợi ý release

- Tag: `mhx-fix-2`
- Title: `Marionette 38.7.2 customization — MHX fix 2`
- Asset cài Blender: `releases/marionette-38.7.2-mixamo-mhx-fix2.zip`
- Nội dung release: phần MHX fix 2 trong `CHANGELOG.md`, yêu cầu Blender 4.4+
  cho offline và phạm vi test Blender 5.2.2.

Đừng dùng ZIP source tự sinh của GitHub làm hướng dẫn cài Blender: cấu trúc
repository chứa docs/tests ngoài module. Dùng asset addon riêng ở trên.

## Thông tin nguồn

Giữ `THIRD_PARTY_NOTICES.md`. Bộ Marionette được cung cấp chưa có LICENSE;
gói này không gán giấy phép mới thay upstream. Khi có thông tin upstream,
bổ sung LICENSE/thông báo nguồn chính xác vào repository và release phù hợp.
