import numpy as np

def baseline_forecast(values, horizon):
    """Transparent baseline: recent level, damped trend and weekly pattern."""
    x = np.asarray(values, dtype=float)
    x = x[np.isfinite(x)]
    if len(x) < 7:
        raise ValueError("At least 7 daily observations are needed.")
    recent = x[-min(14, len(x)):]
    level = float(np.mean(recent))
    if len(x) >= 14:
        trend = float((np.mean(x[-7:])-np.mean(x[-14:-7]))/7)
    else:
        trend = 0.0
    trend = float(np.clip(trend, -level*.02, level*.02))
    seasonal = np.zeros(7)
    if len(x) >= 14:
        tail = x[-min(28,len(x)):]
        residual = tail - tail.mean()
        for day in range(7):
            vals = residual[np.arange(len(tail)) % 7 == day]
            seasonal[day] = vals.mean() if len(vals) else 0
        seasonal = np.clip(seasonal, -level*.08, level*.08)
    prediction = [
        max(0.0, level + trend*(i+1)*.5 + seasonal[(len(x)+i)%7]*.3)
        for i in range(horizon)
    ]
    return prediction

def forecast(values, horizon):
    values = [float(v) for v in values]
    try:
        import torch
        from chronos import ChronosPipeline
        model = ChronosPipeline.from_pretrained(
            "amazon/chronos-t5-small", device_map="cpu", torch_dtype=torch.float32
        )
        context = torch.tensor(values, dtype=torch.float32)
        samples = model.predict(context, prediction_length=horizon, num_samples=20)
        predicted = samples[0].median(dim=0).values.cpu().numpy().tolist()
        method = "Chronos-T5-Small pretrained time-series model"
        note = "General-purpose pretrained time-series model; not trained specifically on municipal water data."
    except Exception:
        predicted = baseline_forecast(values, horizon)
        method = "Statistical baseline (recent average + damped trend + weekly pattern)"
        note = "Chronos was unavailable, so a transparent baseline forecast is shown instead."
    recent_avg = float(np.mean(values[-min(7,len(values)):]))
    forecast_avg = float(np.mean(predicted))
    change = (forecast_avg/recent_avg-1)*100 if recent_avg else 0
    return predicted, method, note, change
