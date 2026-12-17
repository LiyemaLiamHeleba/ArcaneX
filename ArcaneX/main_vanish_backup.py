import argparse
import time
import cv2
from camera import ThreadedCamera
from tracking import HandTracker, PropTracker
from gestures import WaveDetector
from calibration import Calibration
from effects import vignette, caption
from show import Show
from audio import Audio
from config import CAMERA_INDEX, WIDTH, HEIGHT, TARGET_FPS

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--camera',type=int,default=CAMERA_INDEX)
    parser.add_argument('--width',type=int,default=WIDTH)
    parser.add_argument('--height',type=int,default=HEIGHT)
    parser.add_argument('--fps',type=int,default=TARGET_FPS)
    parser.add_argument('--debug',action='store_true')
    parser.add_argument('--fullscreen',action='store_true')
    args = parser.parse_args()
    camera = ThreadedCamera(args.camera,args.width,args.height,args.fps)
    hands = HandTracker()
    props = PropTracker()
    waves = WaveDetector()
    calibration = Calibration()
    show = Show()
    audio = Audio()
    debug = args.debug
    fullscreen = args.fullscreen
    window = 'AR Magic Show - Vanish'
    cv2.namedWindow(window,cv2.WINDOW_NORMAL)
    if fullscreen:
        cv2.setWindowProperty(window,cv2.WND_PROP_FULLSCREEN,cv2.WINDOW_FULLSCREEN)
    prev = time.monotonic()
    fps_ema = 0.0
    last_frame = None
    try:
        while True:
            frame = camera.read()
            if frame is None:
                if last_frame is None:
                    time.sleep(0.03)
                    continue
                frame = last_frame.copy()
            else:
                last_frame = frame.copy()
            now = time.monotonic()
            dt = max(now-prev,0.0001)
            prev = now
            fps_ema = (0.9*fps_ema + 0.1/dt) if fps_ema else 1/dt
            result = hands.process(frame)
            mask, center = props.detect(frame,calibration.hsv_sample)
            wave = waves.update(result,frame.shape,center,now) if show.trick.started is None else False
            state = {'now':now,'wave':wave,'mask':mask,'background':calibration.background,'events':[]}
            show.update(frame,state)
            for event in state['events']:
                audio.play('applause' if event=='complete' else event)
            output = show.render(frame.copy())
            output = vignette(output)
            ready = calibration.background is not None and calibration.hsv_sample is not None
            subtitle = ('Ready: wave your hand across the ball' if ready else
                        'Setup: B empty background, then hold ball at crosshair and press C')
            if show.trick.finished:
                subtitle = 'Vanish complete! R resets trick | B recaptures background'
            caption(output,show.stage,subtitle)
            if not ready:
                Calibration.draw_target(output)
            if debug:
                hands.draw(output,result)
                if mask is not None:
                    overlay = output.copy()
                    overlay[mask>0] = (0,255,0)
                    output = cv2.addWeighted(output,0.78,overlay,0.22,0)
                if center:
                    cv2.circle(output,center,5,(0,255,255),-1)
                cv2.putText(output,f'FPS {fps_ema:.1f} | wave {wave} | prop {center}',
                            (10,75),cv2.FONT_HERSHEY_SIMPLEX,0.55,(255,255,255),2)
            cv2.imshow(window,output)
            key = cv2.waitKey(1)&0xFF
            if key in (27,ord('q')):
                break
            if key==ord('b'):
                calibration.capture_background(frame)
                show.reset()
                print('Background captured. Keep the camera fixed.')
            elif key==ord('c'):
                calibration.sample_colour(frame)
                props.last_mask = props.last_center = None
                props.misses = 0
                print('Colour sampled HSV:',calibration.hsv_sample)
            elif key==ord('r'):
                show.reset()
                print('Trick reset. Remove prop and press B again if background changed.')
            elif key==ord('d'):
                debug = not debug
            elif key==ord('f'):
                fullscreen = not fullscreen
                cv2.setWindowProperty(window,cv2.WND_PROP_FULLSCREEN,
                                      cv2.WINDOW_FULLSCREEN if fullscreen else cv2.WINDOW_NORMAL)
    finally:
        hands.close()
        camera.close()
        audio.close()
        cv2.destroyAllWindows()

if __name__=='__main__':
    main()
