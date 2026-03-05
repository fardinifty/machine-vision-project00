import cv2
import numpy as np
import json
import os


def load_calibration():

    base_dir = os.path.dirname(os.path.dirname(__file__))
    calib_path = os.path.join(base_dir, "calibration", "calibration.json")

    if not os.path.exists(calib_path):
        print("calibration.json not found")
        return None

    with open(calib_path, "r") as f:
        data = json.load(f)

    H = np.array(data["H"], dtype=np.float64)

    print("Calibration matrix successfully loaded")
    return H


def pixel_to_robot(u, v, H):

    p = np.array([u, v, 1.0], dtype=np.float64).reshape(3, 1)

    pr = H @ p
    pr = pr / pr[2]

    X = pr[0][0]
    Y = pr[1][0]

    return float(X), float(Y)


def detect_objects(show_windows=True):

    H = load_calibration()

    if H is None:
        return []

    results = []

    cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    ret, frame = cap.read()
    cap.release()

    if not ret:
        print("Failed to capture image")
        return []

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    color_ranges = {
        "red": [
            ([0,120,70],[10,255,255]),
            ([170,120,70],[179,255,255])
        ],
        "green":[([35,50,50],[85,255,255])],
        "blue":[([90,50,50],[130,255,255])],
        "yellow":[([20,100,100],[35,255,255])]
    }

    kernel = np.ones((5,5),np.uint8)

    for color_name,ranges in color_ranges.items():

        mask=None

        for low,high in ranges:

            low=np.array(low)
            high=np.array(high)

            curr=cv2.inRange(hsv,low,high)

            mask=curr if mask is None else cv2.bitwise_or(mask,curr)

        mask=cv2.morphologyEx(mask,cv2.MORPH_OPEN,kernel,iterations=2)
        mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,kernel,iterations=2)

        contours,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)

        for cnt in contours:

            area=cv2.contourArea(cnt)

            if area<800:
                continue

            M=cv2.moments(cnt)

            if M["m00"]==0:
                continue

            cx=M["m10"]/M["m00"]
            cy=M["m01"]/M["m00"]

            approx=cv2.approxPolyDP(cnt,0.04*cv2.arcLength(cnt,True),True)

            if len(approx)==3:
                shape="triangle"

            elif len(approx)==4:

                x,y,w,h=cv2.boundingRect(approx)
                aspect=w/float(h)

                if 0.9<=aspect<=1.1:
                    shape="square"
                else:
                    shape="rectangle"

            elif len(approx)>4:
                shape="circle"

            else:
                shape="unknown"

            robot_x,robot_y=pixel_to_robot(cx,cy,H)

            results.append({
                "pixel":(float(cx),float(cy)),
                "robot":(robot_x,robot_y),
                "color":color_name,
                "shape":shape
            })

            cv2.drawContours(frame,[cnt],-1,(0,255,0),2)
            cv2.circle(frame,(int(cx),int(cy)),5,(0,0,255),-1)

            label=f"{color_name} {shape}"

            cv2.putText(frame,label,(int(cx)+10,int(cy)-10),
                        cv2.FONT_HERSHEY_SIMPLEX,0.5,(255,0,0),2)

    base_dir=os.path.dirname(os.path.dirname(__file__))
    output_dir=os.path.join(base_dir,"output")
    os.makedirs(output_dir,exist_ok=True)

    output_path=os.path.join(output_dir,"annotated_result.jpg")

    cv2.imwrite(output_path,frame)

    if show_windows:

        cv2.imshow("Detected Objects",frame)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    return results


if __name__=="__main__":

    objs=detect_objects(True)

    print("Objects detected:",len(objs))

    for obj in objs:

        print(obj)