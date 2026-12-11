-- Trọ Gần: MySQL 8.0+ / MariaDB 10.4+, UTF-8.
-- Import into a NEW database. This file never drops existing tables or data.
CREATE DATABASE IF NOT EXISTS tro_gan CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE tro_gan;
CREATE TABLE users (
 id BIGINT PRIMARY KEY AUTO_INCREMENT,
 name VARCHAR(80) NOT NULL,
 email VARCHAR(150) NOT NULL UNIQUE,
 phone VARCHAR(11) NOT NULL,
 password_hash VARCHAR(255) NOT NULL,
 role VARCHAR(10) NOT NULL DEFAULT 'USER',
 active BOOLEAN NOT NULL DEFAULT TRUE,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT ck_user_role CHECK(role IN ('USER','ADMIN'))
);
CREATE TABLE districts (
 id BIGINT PRIMARY KEY AUTO_INCREMENT,
 name VARCHAR(80) NOT NULL UNIQUE
);
CREATE TABLE rooms (
 id BIGINT PRIMARY KEY AUTO_INCREMENT,
 owner_id BIGINT NOT NULL,
 district_id BIGINT NOT NULL,
 title VARCHAR(150) NOT NULL,
 description TEXT NOT NULL,
 address VARCHAR(255) NOT NULL,
 price DECIMAL(12,2) NOT NULL,
 area DECIMAL(7,2) NOT NULL,
 type VARCHAR(30) NOT NULL,
 available BOOLEAN NOT NULL DEFAULT TRUE,
 status VARCHAR(12) NOT NULL DEFAULT 'PENDING',
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY(owner_id) REFERENCES users(id),
 FOREIGN KEY(district_id) REFERENCES districts(id),
 CONSTRAINT ck_room_price CHECK(price BETWEEN 100000 AND 100000000),
 CONSTRAINT ck_room_area CHECK(area BETWEEN 1 AND 1000),
 CONSTRAINT ck_room_status CHECK(status IN ('PENDING','APPROVED','REJECTED','HIDDEN')),
 CONSTRAINT ck_room_type CHECK(type IN ('Phòng trọ','Căn hộ mini','Ở ghép'))
);
CREATE INDEX idx_room_catalog ON rooms(status,district_id,price);
CREATE INDEX idx_room_owner ON rooms(owner_id,id);
CREATE TABLE favorites (
 user_id BIGINT NOT NULL,
 room_id BIGINT NOT NULL,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY(user_id,room_id),
 FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
 FOREIGN KEY(room_id) REFERENCES rooms(id) ON DELETE CASCADE
);
-- Dữ liệu ban đầu cho các khu vực, tài khoản và tin đăng tại Đà Nẵng.
INSERT INTO districts(id,name) VALUES (1,'Liên Chiểu'),(2,'Thanh Khê'),(3,'Hải Châu'),(4,'Sơn Trà'),(5,'Ngũ Hành Sơn'),(6,'Cẩm Lệ');
INSERT INTO users(name,email,phone,password_hash,role) VALUES('Quản trị Trọ Gần','admin@trogan.local','0900000001','210000:aUTVrbUzRF9Lhy2xgDiBbg==:XW9iXBf+VfjxPjfD3Xv9tHKFApnLX8z3zPXeQ/mvFSk=','ADMIN');
INSERT INTO users(name,email,phone,password_hash,role) VALUES('Người đăng An','an@trogan.local','0900000002','210000:YNV9S0csfNClM2NHRSv55g==:2MCrBp+Q8p8JN9WdxEkx62pEuS0TX67LFBbsV/iO7mg=','USER');
INSERT INTO users(name,email,phone,password_hash,role) VALUES('Người tìm Bình','binh@trogan.local','0900000003','210000:szuv246mGxUmyaoEuyE3gw==:J65zIqRU4HnUNMSfIvVAbLTvBmv4SlAmQcdOLmL2DSY=','USER');
INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,available,status) VALUES(2,1,'Phòng có gác gần Đại học Bách khoa','Cách cổng ĐH Bách khoa khoảng 400m, gác lửng cao ráo, có kệ bếp nhỏ và vệ sinh khép kín. Khu trọ có camera để xe tầng trệt, giờ giấc tự do.\nĐiện 3.500 đ/kWh, nước 50.000 đ/người/tháng, wifi miễn phí. Tiền cọc 1 tháng.','120 Nguyễn Lương Bằng, Hòa Khánh',2400000,24,'Phòng trọ',TRUE,'APPROVED');
INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,available,status) VALUES(2,1,'Phòng thoáng, lối đi riêng Hòa Khánh','Phòng nằm trong khu dân cư yên tĩnh gần chợ Hòa Khánh, lối đi riêng không chung chủ. Có cửa sổ lấy gió, quạt treo tường và máy nước nóng.\nĐiện 3.500 đ/kWh, nước 60.000 đ/người/tháng, phơi đồ sân thượng rộng rãi. Phù hợp 1–2 sinh viên ở lâu dài.','35 Âu Cơ, Hòa Khánh',2100000,20,'Phòng trọ',TRUE,'APPROVED');
INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,available,status) VALUES(2,2,'Căn hộ mini có bếp riêng Thanh Khê','Căn hộ mini đầy đủ tiện nghi: điều hòa, tủ lạnh, giường nệm, bếp từ và khu rửa chén riêng. Tòa nhà có thang máy, khóa vân tay và bãi xe tầng hầm.\nĐiện 3.800 đ/kWh, nước 80.000 đ/người/tháng, internet 100.000 đ/phòng. Cọc 1 tháng, hợp đồng tối thiểu 6 tháng.','80 Hà Huy Tập, Thanh Khê',3800000,32,'Căn hộ mini',TRUE,'APPROVED');
INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,available,status) VALUES(2,3,'Phòng trọ yên tĩnh gần trung tâm','Kiệt rộng đường Núi Thành, thuận tiện đi ĐH Kiến trúc và ĐH Đông Á. Phòng trần cao thoáng mát, đã lắp sẵn điều hòa, giường gỗ và bàn làm việc.\nĐiện 3.500 đ/kWh, nước 50.000 đ/người/tháng, wifi tốc độ cao từng tầng. Giờ giấc tự do, ưu tiên giữ vệ sinh chung.','56 Núi Thành, Hòa Cường',2900000,25,'Phòng trọ',TRUE,'APPROVED');
INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,available,status) VALUES(2,4,'Căn hộ mini có ban công Sơn Trà','Căn hộ rộng có cửa kính trượt ra ban công đón nắng sáng, cách cầu Rồng khoảng 5 phút chạy xe. Nội thất gỗ sáng gồm sofa nhỏ, giường đôi, tủ quần áo và khu bếp.\nPhù hợp người đi làm hoặc cặp đôi. Điện 3.800 đ/kWh, nước 80.000 đ/người/tháng, miễn phí gửi xe.','42 Ngô Quyền, An Hải',4500000,38,'Căn hộ mini',TRUE,'APPROVED');
INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,available,status) VALUES(2,5,'Tìm bạn ở ghép gần làng đại học','Cần tìm thêm 1 bạn sinh viên ở ghép (phòng hiện có 1 người), cách khu ĐH CNTT Việt–Hàn khoảng 5 phút đi xe. Phòng rộng 28m², mỗi người có giường riêng, bàn học và kệ đồ.\nGiá 1.200.000 đ/người đã bao gồm wifi và phí rác; điện nước tính theo đồng hồ chia đều.','21 Nam Kỳ Khởi Nghĩa, Hòa Hải',1200000,28,'Ở ghép',TRUE,'APPROVED');
INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,available,status) VALUES(2,6,'Phòng trọ rộng có chỗ để xe Cẩm Lệ','Phòng vuông vức diện tích 30m², dễ kê đồ cho 2–3 người ở. Mặt kiệt thông thoáng gần cầu Hòa Xuân, có chỗ để xe máy rộng ngay trước hiên và góc nấu ăn lát gạch sạch.\nĐiện 3.500 đ/kWh, nước theo đồng hồ nhà nước, cọc 1 tháng.','64 Cách Mạng Tháng Tám, Khuê Trung',2600000,30,'Phòng trọ',TRUE,'APPROVED');
INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,available,status) VALUES(2,2,'Phòng nhỏ phù hợp một người ở','Phòng gọn sạch 18m² ngay trục Điện Biên Phủ, đi lại trung tâm rất tiện. Có sẵn giường đơn, tủ đồ 2 cánh và góc bàn học nhỏ cạnh cửa sổ.\nChi phí tiết kiệm, điện 3.500 đ/kWh, nước 50.000 đ/tháng. Hiện phòng đã có người thuê.','18 Điện Biên Phủ, Thanh Khê',1800000,18,'Phòng trọ',FALSE,'APPROVED');
INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,status) VALUES(3,1,'Phòng tầng 2 có cửa sổ thoáng Hòa Khánh','Phòng tầng 2 sạch sẽ, cửa sổ lớn có rèm đón ánh nắng buổi chiều, nhà vệ sinh riêng lát gạch sáng. Cách chợ Hòa Khánh khoảng 5 phút đi bộ.\nĐiện 3.500 đ/kWh, nước 50.000 đ/người/tháng, cọc 1 tháng.','10 Phạm Như Xương, Hòa Khánh',2300000,22,'Phòng trọ','PENDING');
INSERT INTO favorites(user_id,room_id) VALUES(3,1);
