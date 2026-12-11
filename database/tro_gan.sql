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
-- All identities, addresses, phone numbers and room advertisements below are fictional demo data.
INSERT INTO districts(id,name) VALUES (1,'Liên Chiểu'),(2,'Thanh Khê'),(3,'Hải Châu'),(4,'Sơn Trà'),(5,'Ngũ Hành Sơn'),(6,'Cẩm Lệ');
INSERT INTO users(name,email,phone,password_hash,role) VALUES('Quản trị Trọ Gần','admin@trogan.local','0900000001','210000:aUTVrbUzRF9Lhy2xgDiBbg==:XW9iXBf+VfjxPjfD3Xv9tHKFApnLX8z3zPXeQ/mvFSk=','ADMIN');
INSERT INTO users(name,email,phone,password_hash,role) VALUES('Người đăng An','an@trogan.local','0900000002','210000:YNV9S0csfNClM2NHRSv55g==:2MCrBp+Q8p8JN9WdxEkx62pEuS0TX67LFBbsV/iO7mg=','USER');
INSERT INTO users(name,email,phone,password_hash,role) VALUES('Người tìm Bình','binh@trogan.local','0900000003','210000:szuv246mGxUmyaoEuyE3gw==:J65zIqRU4HnUNMSfIvVAbLTvBmv4SlAmQcdOLmL2DSY=','USER');
INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,available,status) VALUES(2,1,'Phòng có gác gần Đại học Bách khoa','Phòng có gác gần Đại học Bách khoa. Phòng sạch, có khu vệ sinh riêng và chỗ để xe. Điện 3.500 đ/kWh, nước 50.000 đ/người/tháng; internet 80.000 đ/phòng/tháng. Tiền cọc một tháng. Giờ giấc tự do, ưu tiên giữ vệ sinh và yên tĩnh. Đây là tin mẫu phục vụ bài tập, không phải thông tin cho thuê thực tế.','120 Nguyễn Lương Bằng, Hòa Khánh',2400000,24,'Phòng trọ',TRUE,'APPROVED');
INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,available,status) VALUES(2,1,'Phòng thoáng, lối đi riêng Hòa Khánh','Phòng thoáng, lối đi riêng Hòa Khánh. Phòng sạch, có khu vệ sinh riêng và chỗ để xe. Điện 3.500 đ/kWh, nước 50.000 đ/người/tháng; internet 80.000 đ/phòng/tháng. Tiền cọc một tháng. Giờ giấc tự do, ưu tiên giữ vệ sinh và yên tĩnh. Đây là tin mẫu phục vụ bài tập, không phải thông tin cho thuê thực tế.','35 Âu Cơ, Hòa Khánh',2100000,20,'Phòng trọ',TRUE,'APPROVED');
INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,available,status) VALUES(2,2,'Căn hộ mini có bếp riêng Thanh Khê','Căn hộ mini có bếp riêng Thanh Khê. Phòng sạch, có khu vệ sinh riêng và chỗ để xe. Điện 3.500 đ/kWh, nước 50.000 đ/người/tháng; internet 80.000 đ/phòng/tháng. Tiền cọc một tháng. Giờ giấc tự do, ưu tiên giữ vệ sinh và yên tĩnh. Đây là tin mẫu phục vụ bài tập, không phải thông tin cho thuê thực tế.','80 Hà Huy Tập, Thanh Khê',3800000,32,'Căn hộ mini',TRUE,'APPROVED');
INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,available,status) VALUES(2,3,'Phòng trọ yên tĩnh gần trung tâm','Phòng trọ yên tĩnh gần trung tâm. Phòng sạch, có khu vệ sinh riêng và chỗ để xe. Điện 3.500 đ/kWh, nước 50.000 đ/người/tháng; internet 80.000 đ/phòng/tháng. Tiền cọc một tháng. Giờ giấc tự do, ưu tiên giữ vệ sinh và yên tĩnh. Đây là tin mẫu phục vụ bài tập, không phải thông tin cho thuê thực tế.','56 Núi Thành, Hòa Cường',2900000,25,'Phòng trọ',TRUE,'APPROVED');
INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,available,status) VALUES(2,4,'Căn hộ mini có ban công Sơn Trà','Căn hộ mini có ban công Sơn Trà. Phòng sạch, có khu vệ sinh riêng và chỗ để xe. Điện 3.500 đ/kWh, nước 50.000 đ/người/tháng; internet 80.000 đ/phòng/tháng. Tiền cọc một tháng. Giờ giấc tự do, ưu tiên giữ vệ sinh và yên tĩnh. Đây là tin mẫu phục vụ bài tập, không phải thông tin cho thuê thực tế.','42 Ngô Quyền, An Hải',4500000,38,'Căn hộ mini',TRUE,'APPROVED');
INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,available,status) VALUES(2,5,'Tìm bạn ở ghép gần làng đại học','Tìm bạn ở ghép gần làng đại học. Phòng sạch, có khu vệ sinh riêng và chỗ để xe. Điện 3.500 đ/kWh, nước 50.000 đ/người/tháng; internet 80.000 đ/phòng/tháng. Tiền cọc một tháng. Giờ giấc tự do, ưu tiên giữ vệ sinh và yên tĩnh. Đây là tin mẫu phục vụ bài tập, không phải thông tin cho thuê thực tế.','21 Nam Kỳ Khởi Nghĩa, Hòa Hải',1200000,28,'Ở ghép',TRUE,'APPROVED');
INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,available,status) VALUES(2,6,'Phòng trọ rộng có chỗ để xe Cẩm Lệ','Phòng trọ rộng có chỗ để xe Cẩm Lệ. Phòng sạch, có khu vệ sinh riêng và chỗ để xe. Điện 3.500 đ/kWh, nước 50.000 đ/người/tháng; internet 80.000 đ/phòng/tháng. Tiền cọc một tháng. Giờ giấc tự do, ưu tiên giữ vệ sinh và yên tĩnh. Đây là tin mẫu phục vụ bài tập, không phải thông tin cho thuê thực tế.','64 Cách Mạng Tháng Tám, Khuê Trung',2600000,30,'Phòng trọ',TRUE,'APPROVED');
INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,available,status) VALUES(2,2,'Phòng nhỏ phù hợp một người ở','Phòng nhỏ phù hợp một người ở. Phòng sạch, có khu vệ sinh riêng và chỗ để xe. Điện 3.500 đ/kWh, nước 50.000 đ/người/tháng; internet 80.000 đ/phòng/tháng. Tiền cọc một tháng. Giờ giấc tự do, ưu tiên giữ vệ sinh và yên tĩnh. Đây là tin mẫu phục vụ bài tập, không phải thông tin cho thuê thực tế.','18 Điện Biên Phủ, Thanh Khê',1800000,18,'Phòng trọ',FALSE,'APPROVED');
INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,status) VALUES(3,1,'Phòng mẫu đang chờ admin duyệt','Tin mẫu dùng để kiểm thử quy trình duyệt tin. Phòng có cửa sổ, vệ sinh riêng, tiền cọc một tháng.','10 Đường Mẫu, Hòa Khánh',2300000,22,'Phòng trọ','PENDING');
INSERT INTO favorites(user_id,room_id) VALUES(3,1);
