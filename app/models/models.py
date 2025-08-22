import enum
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.database import Base

class RequestStatus(str, enum.Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class ImageStatus(str, enum.Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    DONE = "DONE"
    ERROR = "ERROR"

class ProcessingRequest(Base):
    __tablename__ = "processing_requests"
    id: Mapped[str] = mapped_column(String, primary_key=True, index=True)
    status: Mapped[RequestStatus] = mapped_column(Enum(RequestStatus), default=RequestStatus.PENDING, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    webhook_url: Mapped[str | None] = mapped_column(String, nullable=True)
    output_csv_path: Mapped[str | None] = mapped_column(String, nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)

    products: Mapped[list["Product"]] = relationship("Product", back_populates="request", cascade="all, delete-orphan")

class Product(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    request_id: Mapped[str] = mapped_column(String, ForeignKey("processing_requests.id", ondelete="CASCADE"), index=True)
    serial_number: Mapped[int] = mapped_column(Integer, index=True)
    product_name: Mapped[str] = mapped_column(String, index=True)

    request: Mapped[ProcessingRequest] = relationship("ProcessingRequest", back_populates="products")
    images: Mapped[list["Image"]] = relationship("Image", back_populates="product", cascade="all, delete-orphan")

class Image(Base):
    __tablename__ = "images"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    product_id: Mapped[int] = mapped_column(Integer, ForeignKey("products.id", ondelete="CASCADE"), index=True)
    order_index: Mapped[int] = mapped_column(Integer, default=0)
    input_url: Mapped[str] = mapped_column(Text)
    output_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[ImageStatus] = mapped_column(Enum(ImageStatus), default=ImageStatus.PENDING, index=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)

    product: Mapped[Product] = relationship("Product", back_populates="images")
