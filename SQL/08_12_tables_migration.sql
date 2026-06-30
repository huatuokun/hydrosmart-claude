-- ============================================================
-- 任务08: 预警阈值表 + 阈值参考表 + 变更记录表
-- 任务12: 通知表
-- ============================================================

-- 1. 阈值规则表（与前端 Alarm.vue 完全对齐）
CREATE TABLE IF NOT EXISTS threshold_rule (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    rule_name VARCHAR(100) COMMENT '规则名称',
    device_type VARCHAR(50) COMMENT '设备类型：水位站/流量站/渗流监测/振动监测/闸门',
    data_type VARCHAR(50) COMMENT '数据类型：water_level/rainfall/seepage/vibration/gate',
    level1_threshold DECIMAL(12,3) COMMENT '一级阈值(预警)',
    level2_threshold DECIMAL(12,3) COMMENT '二级阈值(严重)',
    level3_threshold DECIMAL(12,3) COMMENT '三级阈值(紧急)',
    threshold DECIMAL(12,3) COMMENT '兼容阈值（= level1_threshold）',
    unit VARCHAR(20) COMMENT '单位',
    level VARCHAR(20) COMMENT '告警等级：warning/critical/emergency',
    notify_method VARCHAR(50) COMMENT '通知方式：sms/email/wechat/voice',
    status INT DEFAULT 1 COMMENT '状态：1启用 0停用',
    duration_seconds INT DEFAULT 0 COMMENT '持续触发时间(秒)',
    recovery_threshold DECIMAL(12,3) COMMENT '恢复阈值',
    standard_basis VARCHAR(100) COMMENT '行业标准依据',
    remark VARCHAR(500) COMMENT '备注',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_by VARCHAR(50) COMMENT '创建人'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='预警规则表';

-- 2. 阈值参考表（行业标准参考值）
CREATE TABLE IF NOT EXISTS threshold_reference (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    standard_name VARCHAR(100) COMMENT '标准名称',
    device_type VARCHAR(50) COMMENT '设备类型',
    data_type VARCHAR(50) COMMENT '数据类型',
    level1_value DECIMAL(12,3) COMMENT '一级阈值(预警)',
    level2_value DECIMAL(12,3) COMMENT '二级阈值(严重)',
    level3_value DECIMAL(12,3) COMMENT '三级阈值(紧急)',
    unit VARCHAR(20) COMMENT '单位',
    data_source VARCHAR(200) COMMENT '数据来源',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='阈值参考表';

-- 3. 阈值变更记录表
CREATE TABLE IF NOT EXISTS threshold_change_log (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    rule_id BIGINT COMMENT '关联规则ID',
    rule_name VARCHAR(100) COMMENT '规则名称快照',
    field_name VARCHAR(50) COMMENT '变更字段',
    old_value VARCHAR(100) COMMENT '旧值',
    new_value VARCHAR(100) COMMENT '新值',
    changed_by VARCHAR(50) COMMENT '变更人',
    change_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '变更时间',
    reason VARCHAR(500) COMMENT '变更原因'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='阈值变更记录表';

-- 4. 通知表
CREATE TABLE IF NOT EXISTS notification (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    type VARCHAR(30) COMMENT '通知类型：warning/workorder/approval/system',
    title VARCHAR(200) COMMENT '通知标题',
    content VARCHAR(2000) COMMENT '通知内容',
    urgency VARCHAR(20) DEFAULT 'medium' COMMENT '紧急程度：high/medium/low',
    related_module VARCHAR(50) COMMENT '关联模块',
    related_id BIGINT COMMENT '关联业务ID',
    related_type VARCHAR(50) COMMENT '关联业务类型',
    receiver_id BIGINT COMMENT '接收人ID',
    receiver_name VARCHAR(50) COMMENT '接收人姓名',
    is_read INT DEFAULT 0 COMMENT '是否已读：0未读 1已读',
    read_time DATETIME COMMENT '已读时间',
    source VARCHAR(50) COMMENT '来源',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_receiver_read (receiver_id, is_read),
    INDEX idx_type (type),
    INDEX idx_create_time (create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='通知表';

-- ============================================================
-- 种子数据：阈值参考表（行业标准）
-- ============================================================
INSERT INTO threshold_reference (standard_name, device_type, data_type, level1_value, level2_value, level3_value, unit, data_source) VALUES
('SL 258-2017', '水位站', 'water_level', 145.000, 147.000, 150.000, 'm', '水库大坝安全评价导则 - 正常蓄水位145m，设计洪水位147m，校核洪水位150m'),
('DL/T 5315', '流量站', 'rainfall', 50.000, 100.000, 200.000, 'mm/h', '水工混凝土施工规范 - 日降雨强度分级'),
('SL 60-2014', '渗流监测', 'seepage', 5.000, 10.000, 20.000, 'L/s', '土石坝安全监测技术规范 - 渗流量分级预警'),
('GB/T 11348', '振动监测', 'vibration', 4.500, 7.100, 11.200, 'mm/s', '机械振动转轴径向振动测量 - 振动烈度分级'),
('SL 258-2017', '闸门', 'gate', 90.000, 95.000, 100.000, '%', '闸门开度百分比 - 安全运行范围');

-- ============================================================
-- 种子数据：预警规则（初始规则）
-- ============================================================
INSERT INTO threshold_rule (rule_name, device_type, data_type, level1_threshold, level2_threshold, level3_threshold, threshold, unit, level, notify_method, status) VALUES
('水位超限预警', '水位站', 'water_level', 145.000, 147.000, 150.000, 145.000, 'm', 'warning', 'sms,email', 1),
('雨量强降雨预警', '流量站', 'rainfall', 50.000, 100.000, 200.000, 50.000, 'mm/h', 'warning', 'sms,wechat', 1),
('渗流超限预警', '渗流监测', 'seepage', 5.000, 10.000, 20.000, 5.000, 'L/s', 'critical', 'sms,email,voice', 1),
('振动异常预警', '振动监测', 'vibration', 4.500, 7.100, 11.200, 4.500, 'mm/s', 'critical', 'sms,voice', 1);

-- ============================================================
-- 种子数据：通知（测试数据）
-- ============================================================
INSERT INTO notification (type, title, content, urgency, related_module, receiver_id, receiver_name, is_read, source) VALUES
('warning', '水位超限预警', '大坝上游水位达到145.2m，已超过一级预警阈值145m，请密切关注。', 'high', '预警管理', 1, '系统管理员', 0, '自动监测'),
('system', '同步任务完成', '水情数据同步任务已完成，共同步记录128条。', 'low', '数据中台', 1, '系统管理员', 0, '数据同步'),
('approval', '巡检单待审批', '巡检记录 #20260629-001 等待您审批确认。', 'medium', '巡检管理', 1, '系统管理员', 0, '工单系统'),
('workorder', '维修工单派发', '闸门维修工单已派发给技术组，预计3日内完成。', 'medium', '工单管理', 1, '系统管理员', 0, '工单系统'),
('warning', '渗流量异常', '大坝左岸渗流量达到8.5L/s，超过一级预警阈值。', 'high', '预警管理', 1, '系统管理员', 0, '自动监测');
