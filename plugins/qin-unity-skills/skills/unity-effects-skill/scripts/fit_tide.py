"""Identify two motion controls of this fixed-camera rig from RGB only."""
import json
import subprocess

import numpy as np


def read_clip(path):
    fmt = subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
            "-show_entries","stream=width,height,r_frame_rate:frame=best_effort_timestamp_time",
            "-of","json",str(path)])
    info = json.loads(fmt)
    stream, = info["streams"]
    pts = [float(frame["best_effort_timestamp_time"]) for frame in info["frames"]]
    if ((stream["width"],stream["height"])!=(960,540) or len(pts)!=217 or
            not np.allclose(pts,np.arange(217)/60,atol=.00001)):
        raise ValueError("Use a single 960x540 Tide take with 217 consecutive 60 Hz samples from rest.")
    data = subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-f","rawvideo",
                                    "-pix_fmt","rgb24","-"])
    return np.frombuffer(data,dtype=np.uint8).reshape(217,540,960,3)


def track(frames):
    # Median of the bright cores suppresses faint glows and isolated stars.
    result=[]
    for frame in frames[12:55]:
        y,x = np.nonzero((frame[:,:,0]>200)&(frame[:,:,1]>221))
        if len(x)<12:
            raise ValueError("The bright leading points are missing")
        result.append(np.median(np.hypot(x-479.5,y-269.5)))
    return np.array(result)


def fit(video, pilot=None):
    # The 6 m view, center and easing law are known. Fit only odd frames 13...39.
    y = track(read_clip(video))
    ticks = np.arange(12,55)
    use = (ticks%2==1)&(ticks<40)
    if pilot is not None:
        # A bright core trails the material point. Estimate that bias from a provisional render.
        first, frames = pilot
        u = np.clip(ticks[use]/(60*first["gather_s"]),0,1)
        ideal = 90*(.27+(first["radius_m"]-.27)*(1-u*u*(3-2*u)))
        y[use] -= track(frames)[use]-ideal
    grid = np.linspace(.72,1.26,1081)
    u = np.clip(ticks[use][None,:]/(60*grid[:,None]),0,1)
    k = 1-u*u*(3-2*u)
    base = .27*90
    radii = (k*(y[use]-base)).sum(axis=1)/(k*k).sum(axis=1)
    pred = base+k*radii[:,None]
    i = np.argmin(np.mean(abs(pred-y[use]),axis=1))
    radius = (radii[i]+base)/90
    if not 1.35<radius<2.58:
        raise ValueError("Radius outside the locked view")
    return dict(radius_m=round(float(radius),5),gather_s=round(float(grid[i]),5))


def match(video, rebuilt, default):
    rgb = read_clip(video)
    expected = track(rgb)
    ticks = np.arange(12,55)
    held = (ticks%2==0)|(ticks>=40)
    result={}
    for name,clip in (("default",default), ("recovered",rebuilt)):
        error = abs(track(clip)-expected)
        roi = np.s_[:,44:496,254:706]
        # The residual includes H.264 chroma subsampling and quantization.
        def difference(a,b):
            return float(np.abs(a[roi].astype(np.int16)-b[roi]).mean())
        result[name]=dict(held_mean_px=round(float(error[held].mean()),4),
                         held_max_px=round(float(error[held].max()),4),
                         gather_rgb_mae=round(difference(clip[12:55],rgb[12:55]),4),
                         full_rgb_mae=round(difference(clip,rgb),4))
    if (result["recovered"]["held_mean_px"]>2 or result["recovered"]["held_max_px"]>4 or
        result["recovered"]["gather_rgb_mae"] >= result["default"]["gather_rgb_mae"]*.65):
        raise ValueError("The recovered motion did not pass the holdout: "+str(result))
    return result
