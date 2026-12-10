"""Fine-tune an Ultralytics YOLO model on a custom conveyor-belt dataset.

Usage:
    python scripts/train_yolo.py --data path/to/data.yaml --model models/yolo26n.pt --epochs 50
"""

import argparse
from pathlib import Path
from ultralytics import YOLO


def main() -> None:
    parser = argparse.ArgumentParser(description="Fine-tune YOLO for conveyor object detection")
    parser.add_argument("--data", required=True, help="Path to YOLO dataset data.yaml")
    parser.add_argument("--model", default="models/yolo26n.pt", help="Base pretrained YOLO .pt weights")
    parser.add_argument("--epochs", type=int, default=50, help="Number of training epochs")
    parser.add_argument("--imgsz", type=int, default=640, help="Input image size")
    parser.add_argument("--batch", type=int, default=16, help="Batch size")
    parser.add_argument("--device", default="auto", help="Training device (cpu, 0, auto)")
    args = parser.parse_args()

    data_path = Path(args.data)
    if not data_path.is_file():
        raise FileNotFoundError(f"Dataset YAML not found: {data_path}")

    model = YOLO(args.model)
    results = model.train(
        data=str(data_path),
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=None if args.device == "auto" else args.device,
    )
    print("Training complete. Copy weights/best.pt to ml-service/models/best.pt and update YOLO_MODEL_PATH in .env.")
    return results


if __name__ == "__main__":
    main()
