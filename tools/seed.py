"""Rebuild the submission SQL, with PBKDF2 hashes compatible with Passwords.java."""
from pathlib import Path
import hashlib, base64

ROOT=Path(__file__).resolve().parents[1]
def password(value, salt):
    salt=hashlib.sha256(salt.encode()).digest()[:16]
    digest=hashlib.pbkdf2_hmac('sha256',value.encode(),salt,210000)
    return f'210000:{base64.b64encode(salt).decode()}:{base64.b64encode(digest).decode()}'

schema='''-- Trọ Gần: MySQL 8.0+ / MariaDB 10.4+, UTF-8.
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
'''
users=[('Quản trị Trọ Gần','admin@trogan.local','0900000001','ADMIN','Admin@123'),('Người đăng An','an@trogan.local','0900000002','USER','User@123'),('Người tìm Bình','binh@trogan.local','0900000003','USER','User@123')]
def quote(s):return "'"+s.replace("'","''")+"'"
for name,email,phone,role,pw in users:
    schema+='INSERT INTO users(name,email,phone,password_hash,role) VALUES('+','.join(map(quote,[name,email,phone,password(pw,email),role]))+');\n'
samples=[(1,'Phòng có gác gần Đại học Bách khoa','120 Nguyễn Lương Bằng, Hòa Khánh',2400000,24,'Phòng trọ'),(1,'Phòng thoáng, lối đi riêng Hòa Khánh','35 Âu Cơ, Hòa Khánh',2100000,20,'Phòng trọ'),(2,'Căn hộ mini có bếp riêng Thanh Khê','80 Hà Huy Tập, Thanh Khê',3800000,32,'Căn hộ mini'),(3,'Phòng trọ yên tĩnh gần trung tâm','56 Núi Thành, Hòa Cường',2900000,25,'Phòng trọ'),(4,'Căn hộ mini có ban công Sơn Trà','42 Ngô Quyền, An Hải',4500000,38,'Căn hộ mini'),(5,'Tìm bạn ở ghép gần làng đại học','21 Nam Kỳ Khởi Nghĩa, Hòa Hải',1200000,28,'Ở ghép'),(6,'Phòng trọ rộng có chỗ để xe Cẩm Lệ','64 Cách Mạng Tháng Tám, Khuê Trung',2600000,30,'Phòng trọ'),(2,'Phòng nhỏ phù hợp một người ở','18 Điện Biên Phủ, Thanh Khê',1800000,18,'Phòng trọ')]
for i,(district,title,address,price,area,kind) in enumerate(samples):
    desc=f'{title}. Phòng sạch, có khu vệ sinh riêng và chỗ để xe. Điện 3.500 đ/kWh, nước 50.000 đ/người/tháng; internet 80.000 đ/phòng/tháng. Tiền cọc một tháng. Giờ giấc tự do, ưu tiên giữ vệ sinh và yên tĩnh. Đây là tin mẫu phục vụ bài tập, không phải thông tin cho thuê thực tế.'
    schema+=f'INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,available,status) VALUES(2,{district},{quote(title)},{quote(desc)},{quote(address)},{price},{area},{quote(kind)},{"FALSE" if i==7 else "TRUE"},\'APPROVED\');\n'
schema+="INSERT INTO rooms(owner_id,district_id,title,description,address,price,area,type,status) VALUES(3,1,'Phòng mẫu đang chờ admin duyệt','Tin mẫu dùng để kiểm thử quy trình duyệt tin. Phòng có cửa sổ, vệ sinh riêng, tiền cọc một tháng.','10 Đường Mẫu, Hòa Khánh',2300000,22,'Phòng trọ','PENDING');\n"
schema+='INSERT INTO favorites(user_id,room_id) VALUES(3,1);\n'
(ROOT/'database').mkdir(exist_ok=True)
(ROOT/'database/tro_gan.sql').write_text(schema,encoding='utf-8')
print('Generated database/tro_gan.sql')
