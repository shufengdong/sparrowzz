//! 真实CSV经严格sample执行受限NLP，再由后续设点动作消费数值解。
#![cfg(all(feature = "nlp", feature = "ipopt", feature = "dispatch", feature = "tools"))]

use eig_aoe::aoe::sync::{SyncAoe, SyncCommandValue, SyncErrorKind, SyncNlpPolicy, SyncPolicy};
use eig_domain::{Measurement, MeasureValue};

fn point(id: u64, alias: &str) -> Measurement {
    Measurement { point_id: id, point_name: alias.into(), alias_id: alias.into(), is_discrete: false,
        is_computing_point: false, expression: String::new(), trans_expr: String::new(), inv_trans_expr: String::new(),
        change_expr: String::new(), zero_expr: String::new(), data_unit: String::new(), unit: eig_domain::prop::DataUnit::UnitOne,
        upper_limit: 99999.0, lower_limit: -99999.0, alarm_level1_expr: String::new(), alarm_level1: None,
        alarm_level2_expr: String::new(), alarm_level2: None, is_realtime: false, is_soe: false,
        is_remote: false, init_value: 0, desc: String::new() }
}

fn instance() -> SyncAoe {
    instance_with_policy(SyncPolicy { nlp: Some(SyncNlpPolicy::default()), ..SyncPolicy::default() })
}

fn instance_with_policy(policy: SyncPolicy) -> SyncAoe {
    let model = eig_aoe::aoe::parse::parse_model(include_bytes!("other/sync-nlp.csv")).unwrap().remove(0);
    SyncAoe::new(model, &[point(30001, "seed"), point(30002, "cap"), point(30003, "out")], policy).unwrap()
}

#[test]
fn csv_nlp_updates_explicit_locals_before_the_following_setpoint() {
    let mut sync = instance();
    let pass = sync.sample(&[
        MeasureValue::init_analog_with_time(30001, 1.0, 1234),
        MeasureValue::init_analog_with_time(30002, 10.0, 1234),
        MeasureValue::init_analog_with_time(30003, 0.0, 1234),
    ], 1234).unwrap();
    let action = &pass.pass.actions[0].2;
    assert!((action.num_result["x"] - 1.0).abs() < 1e-5);
    assert!((action.num_result["y"] - 3.0).abs() < 1e-5);
    assert_eq!((action.start_time, action.end_time), (1234, 1234));
    assert_eq!(pass.pass.solvers[0].status, "locally_optimal");
    let SyncCommandValue::Analog(value) = pass.commands[0].value else { panic!("应输出模拟设点"); };
    assert!((value - 4.0).abs() < 1e-5);
}

#[test]
fn a_measurement_referenced_only_by_nlp_initial_point_is_required() {
    let mut sync = instance();
    let error = sync.sample(&[
        MeasureValue::init_analog_with_time(30002, 10.0, 1),
        MeasureValue::init_analog_with_time(30003, 0.0, 1),
    ], 1).unwrap_err();
    assert_eq!(error.kind, SyncErrorKind::MissingMeasurement);
    assert_eq!(sync.last_time_ms(), None);
}


#[test]
fn nlp_zero_time_budget_rolls_back_without_a_downstream_command() {
    let mut policy = SyncPolicy { nlp: Some(SyncNlpPolicy::default()), ..SyncPolicy::default() };
    policy.nlp.as_mut().unwrap().time_limit_ms = 0;
    let mut sync = instance_with_policy(policy);
    let before_seed_time = sync.checkpoint().measurement_timestamp(30001);
    let error = sync.sample(&[
        MeasureValue::init_analog_with_time(30001, 1.0, 1234),
        MeasureValue::init_analog_with_time(30002, 10.0, 1234),
        MeasureValue::init_analog_with_time(30003, 0.0, 1234),
    ], 1234).expect_err("超时必须返回错误，不能交付带后续SET_POINTS的SyncPass");
    assert_eq!(error.kind, SyncErrorKind::SolverTimeout);
    assert_eq!(sync.last_time_ms(), None);
    assert_eq!(sync.checkpoint().measurement_timestamp(30001), before_seed_time);
}
