-- Aero 整合平台初始資料 (Jack 產品展示 + Merry 客戶詢價 + 共用帳號)

INSERT INTO users (username, display_name, role, password_plain)
VALUES
    ('jack', 'Jack (產品企劃)', 'admin', 'aero123'),
    ('merry', 'Merry (業務窗口)', 'admin', 'aero123'),
    ('guest', '訪客客戶', 'customer', 'guest123')
ON CONFLICT (username) DO NOTHING;

INSERT INTO products (id, name, category, price, specs, image_url, is_active) VALUES
('P101', 'Aero 靜音無線滑鼠', '輸入裝置', 890, '雙模連線、靜音微動開關', '/assets/images/mouse.webp', TRUE),
('P102', '多功能雷射簡報筆', '簡報配件', 1290, '紅光雷射、支援翻頁與音量控制', '/assets/images/presenter.webp', TRUE),
('P201', '高速雙介面隨身碟', '儲存裝置', 650, 'USB-A 與 Type-C 雙接頭、金屬防潑水外殼', '/assets/images/usb-drive.webp', TRUE),
('P202', '磁吸無線充電盤', '充電配件', 1190, '15W 快充、支援 MagSafe 磁吸', '', TRUE),
('P301', '旗艦降噪無線耳機', '音訊裝置', 3990, '主動式降噪、30 小時續航', '/assets/images/headset.webp', TRUE),
('P302', '輕量化機械鍵盤', '輸入裝置', 2490, '熱插拔軸體、三模無線連線', '', TRUE),
('P401', '極輕薄商務筆電', '電腦主機', 32900, '極窄邊框螢幕、原廠保護套', '/assets/images/laptop.webp', TRUE),
('P402', '多埠 Type-C 集線器', '擴充配件', 1490, 'HDMI 4K 輸出、PD 百瓦快充', '', TRUE),
('P403', '環保玻璃隨行水瓶（新品禮贈）', '禮贈品（暫列）', NULL, '原始資料未提供', '/assets/images/glass-bottle.webp', FALSE)
ON CONFLICT (id) DO NOTHING;

INSERT INTO inquiries (customer_name, company, email, product_id, quantity, estimated_total, notes, status, admin_reply)
SELECT '林小明', '星辰科技股份有限公司', 'ming@star-tech.example.com', 'P101', 20, 17950, '希望下週五前能提供大量採購報價單', '待處理', ''
WHERE NOT EXISTS (SELECT 1 FROM inquiries);

INSERT INTO inquiries (customer_name, company, email, product_id, quantity, estimated_total, notes, status, admin_reply)
SELECT '陳雅婷', '國立暨南國際大學資工系', 'yating@ncnu.example.edu.tw', 'P102', 5, 6600, '系辦研討會簡報使用', '已回覆', '已寄出教育專案 9 折報價單，請查收信箱。'
WHERE (SELECT COUNT(*) FROM inquiries) < 2;
