import numpy as np
import cv2

class Video:
    ASCII_CHARS = ["@", "#", "S", "%", "?", "*", "+", ";", ":", ",", "."]
    char_width = 6
    char_height = 10
    FONT = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.5
    font_thickness = 2
    frame_width = 200
    input_path = ""
    output_path = ""
    vid: cv2.VideoCapture
    out: None

    def __init__(self, input_path: str = "", output_path: str = ""):
        self.input_path = input_path
        self.output_path = output_path

    def change_width(self, new_width: int):
        self.frame_width = new_width

    def change_font_props(self, new_scale: float = 0.5, new_thickness: int = 1):
        self.font_scale = new_scale
        self.font_thickness = new_thickness
    
    def change_font_size(self, font_size):
        self.char_height = font_size
        self.char_width = font_size-4
        

    def get_frame_params(self):
        fps = self.vid.get(cv2.CAP_PROP_FPS)
        frame_width = int(self.vid.get(cv2.CAP_PROP_FRAME_WIDTH))
        frame_height = int(self.vid.get(cv2.CAP_PROP_FRAME_HEIGHT))
        return [fps, frame_width, frame_height]

    def resize_frame(self, frame):
        height, width = frame.shape[:2]
        ratio = height / width
        new_height = int(self.frame_width * ratio)
        return cv2.resize(frame, (self.frame_width, new_height))

    def pixel_to_ascii(self, pixel):
        brightness = int(0.299 * pixel[2] + 0.587 * pixel[1] + 0.114 * pixel[0])
        char_index = int((brightness / 255) * (len(self.ASCII_CHARS) - 1))
        return self.ASCII_CHARS[len(self.ASCII_CHARS)-1-char_index]

    def read_video(self):
        if self.input_path != "" and self.output_path != "":
            self.vid = cv2.VideoCapture(self.input_path)
        else:
            self.vid = cv2.VideoCapture(0)  # Captures camera
        if not self.vid.isOpened():
            print("Can't open video")
            return

    def frame_to_ascii(self, frame):
        h, w, _ = frame.shape
        output_image = np.zeros((h,w,3),dtype=np.uint8)
        
        
        for y in range(0, h, self.char_height):
            for x in range(0, w, self.char_width):
                b,g,r = frame[y,x]
                ascii_char = self.pixel_to_ascii((b,g,r))
                pos_x = x
                pos_y = y + self.char_height
                cv2.putText(output_image, ascii_char,(pos_x, pos_y), self.FONT, self.font_scale, (int(b), int(g), int(r)), self.font_thickness, cv2.LINE_AA)
        
        return output_image

    def process_video(self):
        self.read_video()

        if not self.vid.isOpened():
            print("Can't open video")
            return

        if self.output_path != "":
            frame_props = self.get_frame_params()
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')  # Códec para .mp4
            self.out = cv2.VideoWriter(self.output_path, fourcc, frame_props[0],(frame_props[1], frame_props[2]))
            
            
        try:
            while self.vid.isOpened():
                ret, frame = self.vid.read()
                if ret:
                    resized_frame = self.resize_frame(frame)
                    ascii_img = self.frame_to_ascii(resized_frame)
                    
                    # Show the ASCII frame
                    cv2.imshow("Frame", ascii_img)
                    
                    if self.output_path != "":
                        ascii_img_resized = cv2.resize(ascii_img, (frame_props[1], frame_props[2]))
                        self.out.write(ascii_img_resized)

                    
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
                else:
                    break

        finally:
            self.vid.release()
            if self.output_path != "":
                self.out.release()
            cv2.destroyAllWindows()

def main():
    ascii = Video()
    ascii.change_width(800)
    ascii.change_font_props()
    ascii.change_font_size(14)
    ascii.process_video()

if __name__ == "__main__":
    main()
