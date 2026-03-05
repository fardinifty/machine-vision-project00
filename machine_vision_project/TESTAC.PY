from machine_vision_project.perception.detect_color import detect_objects

# Step 1: Put the REAL robot coordinate here
REAL_X = 300.0
REAL_Y = 0.0

# Step 2: Detect object
results = detect_objects(show_windows=True)

if len(results) == 0:
    print("No object detected")
    exit()

detected_x, detected_y = results[0]["robot"]

# Step 3: Compute error
error_x = abs(REAL_X - detected_x)
error_y = abs(REAL_Y - detected_y)

print("\n===== Accuracy Test Result =====")
print(f"Real Robot X: {REAL_X}")
print(f"Detected X  : {detected_x:.2f}")
print(f"Error X     : {error_x:.2f} mm")

print(f"\nReal Robot Y: {REAL_Y}")
print(f"Detected Y  : {detected_y:.2f}")
print(f"Error Y     : {error_y:.2f} mm")

total_error = (error_x**2 + error_y**2)**0.5
print(f"\nTotal Position Error: {total_error:.2f} mm")