-- 1. الفروع
create table branch (
    branch_id   char(4) primary key,
    branch_name varchar(30) not null,
    city        varchar(20),
    phone       varchar(15),
    budget      numeric(12,2) check (budget >= 0)
);

-- 2. المهندسين والفنيين
create table mechanic (
    mech_id       char(5) primary key,
    name          varchar(30) not null,
    specialty     varchar(20),
    salary        numeric(10,2) check (salary >= 0),
    hire_date     date,
    branch_id     char(4),
    supervisor_id char(5),
    foreign key (branch_id) references branch(branch_id),
    foreign key (supervisor_id) references mechanic(mech_id)
);

-- 3. أنواع الصيانة (Catalog موحد لكل الفروع)
create table service_type (
    service_id   varchar(8) primary key,
    service_name varchar(40) not null,
    price        numeric(8,2) check (price >= 0),
    est_hours    int check (est_hours > 0)
);

-- 4. العملاء
create table customer (
    cust_id    varchar(8) primary key,
    name       varchar(30) not null,
    phone      varchar(15) unique,
    email      varchar(50),
    fav_branch char(4),
    foreign key (fav_branch) references branch(branch_id)
);

-- 5. السيارات (جديد)
create table vehicle (
    vehicle_id varchar(8) primary key,
    cust_id    varchar(8) not null,
    plate_no   varchar(15) not null unique,
    make       varchar(25) not null,
    model      varchar(25) not null,
    model_year int check (model_year >= 1980),
    mileage    int check (mileage >= 0),
    foreign key (cust_id) references customer(cust_id)
);

-- 6. المواعيد
create table appointment (
    app_id     varchar(8) primary key,
    app_date   date not null,
    shift      varchar(10) check (shift in ('Morning', 'Evening')),
    status     varchar(15) check (status in ('Scheduled', 'Completed', 'Cancelled')),
    branch_id  char(4) not null,
    vehicle_id varchar(8) not null,
    foreign key (branch_id) references branch(branch_id),
    foreign key (vehicle_id) references vehicle(vehicle_id)
);

-- 7. أوامر الشغل
create table service_order (
    order_id   varchar(8) primary key,
    vehicle_id varchar(8) not null,
    service_id varchar(8) not null,
    branch_id  char(4) not null,
    app_id     varchar(8), -- يقبل NULL في حالة الـ Walk-in بدون حجز مسبق
    order_date date not null,
    status     varchar(15) check (status in ('Pending', 'In Progress', 'Completed', 'Cancelled')),
    notes      varchar(100),
    foreign key (vehicle_id) references vehicle(vehicle_id),
    foreign key (service_id) references service_type(service_id),
    foreign key (branch_id) references branch(branch_id),
    foreign key (app_id) references appointment(app_id)
);

-- 8. توزيع الفنيين على أوامر الشغل
create table works_on (
    mech_id      char(5),
    order_id     varchar(8),
    hours_worked numeric(4,1) check (hours_worked > 0),
    primary key (mech_id, order_id),
    foreign key (mech_id) references mechanic(mech_id),
    foreign key (order_id) references service_order(order_id)
);

-- 9. مخزن قطع الغيار (جديد)
create table spare_part (
    part_id       varchar(8) primary key,
    part_name     varchar(40) not null,
    category      varchar(25),
    unit_price    numeric(8,2) not null check (unit_price >= 0),
    stock_qty     int not null check (stock_qty >= 0),
    reorder_level int not null check (reorder_level >= 0)
);

-- 10. قطع الغيار المستخدمة في كل أمر شغل (جديد)
create table order_part (
    order_id   varchar(8),
    part_id    varchar(8),
    quantity   int not null check (quantity > 0),
    unit_price numeric(8,2) not null check (unit_price >= 0),
    primary key (order_id, part_id),
    foreign key (order_id) references service_order(order_id),
    foreign key (part_id) references spare_part(part_id)
);

-- 11. المدفوعات (جديد)
create table payment (
    payment_id     varchar(8) primary key,
    order_id       varchar(8) not null,
    payment_date   date not null,
    amount         numeric(10,2) not null check (amount > 0),
    payment_method varchar(15) check (payment_method in ('Cash', 'Card', 'Instapay')),
    payment_status varchar(15) check (payment_status in ('Paid', 'Pending', 'Refunded')),
    foreign key (order_id) references service_order(order_id)
);