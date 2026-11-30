-- ============================================================
-- Phase 2: Seed Data (Auto Service Center Management System)
-- الترتيب يراعي علاقات الـ Foreign Keys
-- ============================================================

-- 1. الفروع (5 فروع - BR05 فرع جديد بدون أوامر شغل حالياً)
insert into branch (branch_id, branch_name, city, phone, budget) values
('BR01', 'Nasr City Hub',   'Cairo',      '0222741100', 850000.00),
('BR02', 'Maadi Center',    'Cairo',      '0225192200', 720000.00),
('BR03', 'Zagazig Station', 'Sharqia',    '0552343300', 500000.00),
('BR04', 'Smouha Workshop', 'Alexandria', '034284400',  640000.00),
('BR05', 'Mansoura Branch', 'Dakahlia',   '0502265500', 450000.00);

-- 2. المهندسين والفنيين (المشرفين أولاً عشان الـ Self-Referencing FK)
insert into mechanic (mech_id, name, specialty, salary, hire_date, branch_id, supervisor_id) values
('M1001', 'Tarek Mansour',  'Engine',       18000.00, '2021-03-15', 'BR01', null),
('M1002', 'Khaled Zaki',    'Electric',     14000.00, '2022-06-01', 'BR01', 'M1001'),
('M1003', 'Omar Sherif',    'Suspension',   11500.00, '2023-01-10', 'BR01', 'M1002'),
('M1010', 'Mostafa Adel',   'Engine',       13500.00, '2023-09-20', 'BR01', 'M1001'),
('M1004', 'Sami Darwish',   'Engine',       17500.00, '2020-11-05', 'BR02', null),
('M1005', 'Nadia Kamel',    'Diagnostics',  15000.00, '2022-02-18', 'BR02', 'M1004'),
('M1012', 'Karim Essam',    'Brakes',       null,     '2026-10-01', 'BR02', 'M1004'), -- متدرب (salary = NULL)
('M1006', 'Rami Nabil',     'AC & Cooling', 13000.00, '2021-08-12', 'BR03', null),
('M1007', 'Heba Adel',      'Electric',     null,     '2026-09-15', 'BR03', 'M1006'), -- متدربة (salary = NULL)
('M1008', 'Youssef Dar',    'Brakes',       12500.00, '2022-05-22', 'BR04', null),
('M1009', 'Hassan Fathy',   'Suspension',   11000.00, '2024-04-01', 'BR04', 'M1008'),
('M1011', 'Mahmoud Sabry',  'Diagnostics',  14500.00, '2026-08-01', 'BR05', null);    -- فرع جديد بدون أوامر

-- 3. أنواع الصيانة (Catalog موحد - SRV-10 لسه ما اتطلبتش)
insert into service_type (service_id, service_name, price, est_hours) values
('SRV-01', 'Oil Change',             1200.00, 1),
('SRV-02', 'Full Engine Tune-up',    4500.00, 4),
('SRV-03', 'Brake Pad Replacement',  2200.00, 2),
('SRV-04', 'Computer Diagnostics',    800.00, 1),
('SRV-05', 'AC Gas Refill',          1500.00, 2),
('SRV-06', 'Suspension Overhaul',    5500.00, 5),
('SRV-07', 'Battery Replacement',    1000.00, 1),
('SRV-08', 'Wheel Alignment',         900.00, 1),
('SRV-09', 'Transmission Service',   3800.00, 3),
('SRV-10', 'Paint & Body Polish',    3000.00, 4);

-- 4. العملاء (10 عملاء - بعضهم بدون email أو fav_branch)
insert into customer (cust_id, name, phone, email, fav_branch) values
('C001', 'Ahmed Ali',       '01011112222', 'ahmed.ali@mail.com',    'BR01'),
('C002', 'Sara Mahmoud',    '01122223333', 'sara.m@mail.com',       'BR02'),
('C003', 'Mona Hassan',     '01233334444', null,                    'BR03'),
('C004', 'Ziad Tarek',      '01544445555', 'ziad.tarek@mail.com',   null),
('C005', 'Laila Samir',     '01055556666', 'laila.samir@mail.com',  'BR04'),
('C006', 'Hossam Ibrahim',  '01066667777', null,                    'BR01'),
('C007', 'Nourhan Waleed',  '01177778888', 'nourhan.w@mail.com',    'BR02'),
('C008', 'Sherif Gamal',    '01288889999', 'sherif.g@mail.com',     'BR03'),
('C009', 'Dina Ashraf',     '01599990000', null,                    null),
('C010', 'Amr Khaled',      '01022334455', 'amr.khaled@mail.com',   'BR05'); -- عميل جديد بدون صيانات

-- 5. السيارات (12 عربية - C001 و C002 عندهم عربيتين)
insert into vehicle (vehicle_id, cust_id, plate_no, make, model, model_year, mileage) values
('V001', 'C001', 'ABC-1234', 'Toyota',     'Corolla',  2021,  68000),
('V002', 'C001', 'DEF-5678', 'Kia',        'Sportage', 2023,  32000),
('V003', 'C002', 'GHI-9012', 'Hyundai',    'Elantra',  2020,  95000),
('V004', 'C002', 'JKL-3456', 'Chevrolet',  'Optra',    2018, 142000),
('V005', 'C003', 'MNO-7890', 'Kia',        'Cerato',   2022,  54000),
('V006', 'C004', 'PQR-1122', 'MG',         'MG 5',     2023,  27000),
('V007', 'C005', 'STU-3344', 'Nissan',     'Sunny',    2019, 118000),
('V008', 'C006', 'VWX-5566', 'Toyota',     'Yaris',    2021,  61000),
('V009', 'C007', 'YZA-7788', 'Hyundai',    'Tucson',   2024,  15000),
('V010', 'C008', 'BCD-9900', 'Renault',    'Logan',    2017, 165000),
('V011', 'C009', 'EFG-2468', 'Mitsubishi', 'Lancer',   2016, null),   -- عداد غير مسجّل
('V012', 'C010', 'HIJ-1357', 'Skoda',      'Octavia',  2024,   9000); -- عربية بدون صيانات

-- 6. المواعيد (12 موعد بحالات مختلفة)
insert into appointment (app_id, app_date, shift, status, branch_id, vehicle_id) values
('APP-101', '2026-11-18', 'Morning', 'Completed', 'BR01', 'V001'),
('APP-102', '2026-11-19', 'Evening', 'Completed', 'BR01', 'V002'),
('APP-103', '2026-11-20', 'Morning', 'Completed', 'BR02', 'V003'),
('APP-104', '2026-11-20', 'Evening', 'Cancelled', 'BR02', 'V004'),
('APP-105', '2026-11-21', 'Morning', 'Completed', 'BR03', 'V005'),
('APP-106', '2026-11-22', 'Morning', 'Completed', 'BR04', 'V006'),
('APP-107', '2026-11-23', 'Evening', 'Completed', 'BR04', 'V007'),
('APP-108', '2026-11-24', 'Morning', 'Completed', 'BR01', 'V008'),
('APP-109', '2026-11-25', 'Morning', 'Completed', 'BR02', 'V009'),
('APP-110', '2026-11-26', 'Evening', 'Scheduled', 'BR03', 'V010'),
('APP-111', '2026-11-28', 'Morning', 'Scheduled', 'BR01', 'V001'), -- حجز قادم بدون أمر شغل بعد
('APP-112', '2026-11-29', 'Evening', 'Cancelled', 'BR02', 'V003'); -- حجز ملغي بدون أمر شغل

-- 7. أوامر الشغل (14 أمر شغل - يشمل Walk-in بدون موعد)
insert into service_order (order_id, vehicle_id, service_id, branch_id, app_id, order_date, status, notes) values
('ORD-001', 'V001', 'SRV-01', 'BR01', 'APP-101', '2026-11-18', 'Completed',   'Routine 65k oil change'),
('ORD-002', 'V002', 'SRV-02', 'BR01', 'APP-102', '2026-11-19', 'Completed',   'Replaced spark plugs and filters'),
('ORD-003', 'V003', 'SRV-03', 'BR02', 'APP-103', '2026-11-20', 'Completed',   'Front pads worn out'),
('ORD-004', 'V004', 'SRV-04', 'BR02', 'APP-104', '2026-11-20', 'Cancelled',   'Customer cancelled before inspection'),
('ORD-005', 'V005', 'SRV-05', 'BR03', 'APP-105', '2026-11-21', 'Completed',   'AC cooling restored'),
('ORD-006', 'V006', 'SRV-06', 'BR04', 'APP-106', '2026-11-22', 'In Progress', 'Waiting for rear alignment check'),
('ORD-007', 'V007', 'SRV-07', 'BR04', 'APP-107', '2026-11-23', 'Completed',   null),
('ORD-008', 'V008', 'SRV-09', 'BR01', 'APP-108', '2026-11-24', 'Completed',   'Full transmission fluid flush'),
('ORD-009', 'V009', 'SRV-04', 'BR02', 'APP-109', '2026-11-25', 'Completed',   'No error codes found'),
('ORD-010', 'V010', 'SRV-01', 'BR03', 'APP-110', '2026-11-26', 'Pending',     null),
('ORD-011', 'V001', 'SRV-08', 'BR01', null,      '2026-11-25', 'Completed',   'Walk-in wheel alignment'),
('ORD-012', 'V003', 'SRV-01', 'BR02', null,      '2026-11-26', 'Completed',   'Walk-in express oil change'),
('ORD-013', 'V011', 'SRV-03', 'BR03', null,      '2026-11-27', 'In Progress', 'Walk-in urgent brake noise'),
('ORD-014', 'V005', 'SRV-04', 'BR01', null,      '2026-11-27', 'Completed',   null);

-- 8. توزيع الفنيين على أوامر الشغل
insert into works_on (mech_id, order_id, hours_worked) values
('M1001', 'ORD-001', 1.0),
('M1001', 'ORD-002', 3.5),
('M1002', 'ORD-002', 2.0),
('M1010', 'ORD-002', 2.5),
('M1004', 'ORD-003', 2.0),
('M1006', 'ORD-005', 2.0),
('M1007', 'ORD-005', 1.5),
('M1008', 'ORD-006', 3.0),
('M1009', 'ORD-006', 4.5),
('M1008', 'ORD-007', 1.0),
('M1001', 'ORD-008', 3.0),
('M1010', 'ORD-008', 2.5),
('M1005', 'ORD-009', 1.0),
('M1006', 'ORD-010', null), -- أمر Pending لسه ما بدأش
('M1003', 'ORD-011', 1.0),
('M1004', 'ORD-012', 1.0),
('M1006', 'ORD-013', 1.5),
('M1002', 'ORD-014', 1.0);

-- 9. مخزن قطع الغيار (10 قطع - منها نافذ ومنخفض وغير مستخدم)
insert into spare_part (part_id, part_name, category, unit_price, stock_qty, reorder_level) values
('PRT-01', 'Synthetic Engine Oil 5W-30', 'Fluids',       950.00, 40, 10),
('PRT-02', 'Oil Filter',                 'Engine',       250.00,  8, 15), -- مخزون منخفض
('PRT-03', 'Spark Plugs Set',            'Engine',      1100.00, 12, 10),
('PRT-04', 'Front Brake Pads',           'Brakes',      1400.00,  5, 10), -- مخزون منخفض
('PRT-05', 'Air Filter',                 'Engine',       300.00, 25, 10),
('PRT-06', 'AC Refrigerant Gas R134a',   'AC & Cooling', 600.00,  0,  5), -- نفد من المخزن
('PRT-07', 'Car Battery 70Ah',           'Electric',    3200.00,  4,  5), -- مخزون منخفض
('PRT-08', 'Front Shock Absorbers Pair', 'Suspension',  2800.00,  9,  6),
('PRT-09', 'Transmission Fluid',         'Fluids',      1300.00, 14,  6),
('PRT-10', 'Wiper Blades Pair',          'Accessories',  350.00, 20,  8); -- لم تُستخدم بعد

-- 10. قطع الغيار المستخدمة في أوامر الشغل
insert into order_part (order_id, part_id, quantity, unit_price) values
('ORD-001', 'PRT-01', 1,  950.00),
('ORD-001', 'PRT-02', 1,  250.00),
('ORD-002', 'PRT-03', 1, 1100.00),
('ORD-002', 'PRT-05', 1,  300.00),
('ORD-002', 'PRT-02', 1,  250.00),
('ORD-003', 'PRT-04', 1, 1350.00), -- سعر تاريخي مختلف قليلاً عن السعر الحالي
('ORD-005', 'PRT-06', 1,  600.00),
('ORD-006', 'PRT-08', 1, 2800.00),
('ORD-007', 'PRT-07', 1, 3200.00),
('ORD-008', 'PRT-09', 2, 1300.00),
('ORD-012', 'PRT-01', 1,  950.00),
('ORD-012', 'PRT-02', 1,  250.00),
('ORD-013', 'PRT-04', 1, 1400.00);

-- 11. المدفوعات (تشمل دفعات مقسمة، مدفوعة، معلّقة، ومستردة)
insert into payment (payment_id, order_id, payment_date, amount, payment_method, payment_status) values
('PAY-001', 'ORD-001', '2026-11-18', 2400.00, 'Card',     'Paid'),
('PAY-002', 'ORD-002', '2026-11-19', 3000.00, 'Cash',     'Paid'),     -- دفعة أولى
('PAY-003', 'ORD-002', '2026-11-19', 3150.00, 'Instapay', 'Paid'),     -- دفعة ثانية
('PAY-004', 'ORD-003', '2026-11-20', 3550.00, 'Card',     'Paid'),
('PAY-005', 'ORD-004', '2026-11-20',  800.00, 'Instapay', 'Refunded'), -- أمر ملغي ومبلغ مسترد
('PAY-006', 'ORD-005', '2026-11-21', 2100.00, 'Cash',     'Paid'),
('PAY-007', 'ORD-006', '2026-11-22', 4000.00, 'Card',     'Pending'),  -- دفعة معلقة
('PAY-008', 'ORD-007', '2026-11-23', 4200.00, 'Cash',     'Paid'),
('PAY-009', 'ORD-008', '2026-11-24', 6400.00, 'Instapay', 'Paid'),
('PAY-010', 'ORD-009', '2026-11-25',  800.00, 'Cash',     'Paid'),
('PAY-011', 'ORD-011', '2026-11-25',  900.00, 'Cash',     'Paid');
-- لاحظ: ORD-010, ORD-012, ORD-013, ORD-014 بدون مدفوعات بعد (حالات ممتازة لكشف الفواتير غير المسددة)