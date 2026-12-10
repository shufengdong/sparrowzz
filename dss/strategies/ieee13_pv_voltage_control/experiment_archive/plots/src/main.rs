//! 用 Plotters 从真实样本生成可放入 PPT 的独立 SVG 图。

use std::{error::Error, fs, path::Path};
use plotters::prelude::*;

fn main() -> Result<(), Box<dyn Error>> {
    let args = std::env::args().skip(1).collect::<Vec<_>>();
    if args.len() < 3 { return Err("用法：绘图程序 输出.svg 标签=样本.csv 标签=样本.csv ...".into()); }
    let mut data = Vec::new();
    for argument in &args[1..] {
        let (label, path) = argument.split_once('=').ok_or("输入需要标签=路径")?;
        let csv = fs::read_to_string(path)?;
        let rows = csv.lines().skip(1).map(|line| line.split(',').take(11)
            .map(str::parse::<f64>).collect::<Result<Vec<_>, _>>()).collect::<Result<Vec<_>, _>>()?;
        if rows.is_empty() { return Err("样本为空".into()); }
        data.push((label.to_owned(), rows));
    }
    if let Some(parent) = Path::new(&args[0]).parent() { fs::create_dir_all(parent)?; }
    let root = SVGBackend::new(&args[0], (1440, 1200)).into_drawing_area();
    root.fill(&WHITE)?;
    let panes = root.split_evenly((4, 1));
    let palette = [RGBColor(100, 110, 125), RGBColor(220, 80, 60), RGBColor(25, 135, 130), RGBColor(85, 85, 190), RGBColor(185, 110, 20)];
    let end = data[0].1.last().unwrap()[0] / 60.0;
    for (panel, (column, scale, title, unit)) in [
        (3, 1.0, "全网最高相电压：比较策略效果", "pu"),
        (6, 1e-6, "逆变器实际无功：观察动作过程", "Mvar"),
        (5, 1e-6, "逆变器实际有功：观察限发代价", "MW"),
        (1, 1.0, "外部负荷变化：各版本使用相同输入", "倍率"),
    ].into_iter().enumerate() {
        let values = data.iter().flat_map(|(_, rows)| rows.iter().map(|r| r[column] * scale)).collect::<Vec<_>>();
        let min = values.iter().copied().fold(f64::INFINITY, f64::min);
        let max = values.iter().copied().fold(f64::NEG_INFINITY, f64::max);
        let pad = ((max - min) * 0.15).max(if panel == 0 {0.005} else {0.05});
        let lower = if panel == 0 {(min - pad).min(1.045)} else {min - pad};
        let upper = if panel == 0 {(max + pad).max(1.055)} else {max + pad};
        let mut chart = ChartBuilder::on(&panes[panel]).caption(title, ("sans-serif", 24))
            .margin(12).x_label_area_size(36).y_label_area_size(90)
            .build_cartesian_2d(0.0..end, lower..upper)?;
        chart.configure_mesh().x_desc("仿真时间 / min").y_desc(unit).x_labels(11).y_labels(6).max_light_lines(0).label_style(("sans-serif", 17))
            .axis_desc_style(("sans-serif", 18)).light_line_style(RGBColor(225, 230, 235)).draw()?;
        if panel == 0 {
            chart.draw_series(LineSeries::new([(0.0, 1.05), (end, 1.05)], BLACK.mix(0.65).stroke_width(1)))?
                .label("研究上限 1.05 pu").legend(|(x,y)| PathElement::new([(x,y),(x+24,y)], BLACK));
        }
        for (index, (label, rows)) in data.iter().enumerate() {
            if panel == 3 && index > 0 { continue; }
            let color = palette[index % palette.len()];
            chart.draw_series(LineSeries::new(rows.iter().map(|r| (r[0] / 60.0, r[column] * scale)), color.stroke_width(2)))?
                .label(label).legend(move |(x,y)| PathElement::new([(x,y),(x+24,y)], color.stroke_width(3)));
        }
        if panel < 3 { chart.configure_series_labels().background_style(WHITE.mix(0.9))
            .border_style(RGBColor(220, 225, 230)).label_font(("sans-serif", 17)).draw()?; }
    }
    root.present()?;
    println!("已生成 {}", args[0]);
    Ok(())
}
