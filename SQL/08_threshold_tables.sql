-- ============================================================
-- 阈值管理系统 — 建表脚本
-- 对应问题编号：08 预警阈值表与阈值规则优化
-- 执行环境：MySQL 182.92.31.254:3306 / water
-- 执行方式：mysql -u he -phe2026 water < 08_threshold_tables.sql
-- ============================================================

-- 1. 阈值参考表（行业标准参考值，只读数据）
CREATE TABLE IF NOT EXISTS threshold_reference (
  id              BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
  device_type     VARCHAR(50)  NOT NULL COMMENT '设备类型：水位站/流量站/渗流监测/振动监测',
  param_name      VARCHAR(100) NOT NULL COMMENT '参数名称：上游水位/下泄流量/渗流量/机组振动',
  normal_min      DECIMAL(12,3) DEFAULT NULL COMMENT '正常范围下限',
  normal_max      DECIMAL(12,3) DEFAULT NULL COMMENT '正常范围上限',
  warning_threshold DECIMAL(12,3) DEFAULT NULL COMMENT '预警阈值（行业标准）',
  alarm_threshold DECIMAL(12,3) DEFAULT NULL COMMENT '报警阈值（行业标准）',
  unit            VARCHAR(20)  DEFAULT NULL COMMENT '单位：m / m³/s / L/s / mm',
  reference_standard VARCHAR(100) DEFAULT NULL COMMENT '参考标准：SL 258-2017 / DL/T 5315 / SL 60-2014 / GB/T 11348',
  remark          VARCHAR(500) DEFAULT NULL COMMENT '备注说明',
  create_time     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  INDEX idx_device (device_type),
  INDEX idx_param  (param_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='阈值参考表（行业标准）';

-- 种子数据：达岱水电站常用阈值参考
INSERT INTO threshold_reference (device_type, param_name, normal_min, normal_max, warning_threshold, alarm_threshold, unit, reference_standard) VALUES
('水位站', '上游水位',  280.000, 288.000, 290.000, 295.000, 'm',    'SL 258-2017'),
('水位站', '下游水位',  240.000, 248.000, 250.000, 255.000, 'm',    'SL 258-2017'),
('流量站', '下泄流量',    0.000, 500.000, 800.000, 1200.000, 'm³/s', 'DL/T 5315'),
('渗流监测', '渗流量',    0.000,   5.000,   8.000,   12.000, 'L/s',  'SL 60-2014'),
('振动监测', '机组振动',  0.000,   0.050,   0.080,    0.120, 'mm',   'GB/T 11348');


-- 2. 生效规则表（用户可配置的当前生效阈值）
--    与前端 Alarm.vue 的字段对齐：ruleName, deviceType, dataType, threshold, level, notifyMethod, status
--    在此基础上扩展三级阈值、持续时间、恢复阈值、审批等字段
CREATE TABLE IF NOT EXISTS threshold_rule (
  id                  BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
  reference_id        BIGINT       DEFAULT NULL COMMENT '关联 threshold_reference.id（可选）',
  rule_name           VARCHAR(128) NOT NULL COMMENT '规则名称（前端 ruleName）',
  device_type         VARCHAR(50)  NOT NULL COMMENT '关联设备类型（前端 deviceType）',
  data_type           VARCHAR(100) DEFAULT NULL COMMENT '数据类型（前端 dataType）',
  station_id          VARCHAR(50)  DEFAULT NULL COMMENT '具体测点ID（NULL=全局生效）',

  -- 三级阈值
  level1_threshold    DECIMAL(12,3) DEFAULT NULL COMMENT '关注阈值',
  level2_threshold    DECIMAL(12,3) DEFAULT NULL COMMENT '预警阈值',
  level3_threshold    DECIMAL(12,3) DEFAULT NULL COMMENT '报警阈值',
  threshold_desc      VARCHAR(200)  DEFAULT NULL COMMENT '阈值描述（兼容前端 threshold 字段，如 "≥145m"）',

  -- 触发条件
  duration_seconds    INT       DEFAULT 0 COMMENT '持续时间（秒），0=立即触发',
  recovery_threshold  DECIMAL(12,3) DEFAULT NULL COMMENT '恢复阈值（低于此值解除告警）',
  unit                VARCHAR(16)   DEFAULT NULL COMMENT '单位',

  -- 通知 & 级别
  level               VARCHAR(20)   NOT NULL DEFAULT '一般' COMMENT '告警级别：紧急/严重/一般（前端 level）',
  notify_method       VARCHAR(100)  DEFAULT NULL COMMENT '通知方式（前端 notifyMethod，如 短信+电话+推送）',

  -- 状态 & 审批
  status              TINYINT   NOT NULL DEFAULT 1 COMMENT '启用状态：1=启用 0=禁用（前端 status）',
  approval_status     TINYINT   NOT NULL DEFAULT 0 COMMENT '审批状态：0=待审批 1=已审批 2=驳回',
  approved_by         VARCHAR(50)   DEFAULT NULL COMMENT '审批人',
  approved_at         DATETIME      DEFAULT NULL COMMENT '审批时间',

  created_by          VARCHAR(50)   DEFAULT NULL COMMENT '创建人',
  create_time         DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  update_time         DATETIME DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',

  INDEX idx_device (device_type),
  INDEX idx_station (station_id),
  INDEX idx_status (status, approval_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='生效阈值规则表';


-- 3. 变更记录表（审计日志）
CREATE TABLE IF NOT EXISTS threshold_change_log (
  id              BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
  rule_id         BIGINT       NOT NULL COMMENT '关联 threshold_rule.id',
  rule_name       VARCHAR(128) DEFAULT NULL COMMENT '规则名称（冗余，方便查询）',
  field_name      VARCHAR(50)  NOT NULL COMMENT '修改的字段名',
  old_value       VARCHAR(200) DEFAULT NULL COMMENT '修改前的值',
  new_value       VARCHAR(200) DEFAULT NULL COMMENT '修改后的值',
  change_reason   VARCHAR(500) DEFAULT NULL COMMENT '修改原因',
  changed_by      VARCHAR(50)  NOT NULL COMMENT '修改人',
  change_time     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '修改时间',
  INDEX idx_rule (rule_id),
  INDEX idx_time (change_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='阈值变更记录表（审计日志）';
