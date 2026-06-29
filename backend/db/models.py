from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import datetime

Base = declarative_base()

class Trade(Base):
    __tablename__ = "trades"
    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String, nullable=False)
    asset_class = Column(String, nullable=False)
    action = Column(String, nullable=False)  # buy/sell
    entry_price = Column(Float, nullable=False)
    exit_price = Column(Float)
    quantity = Column(Float, nullable=False)
    entry_time = Column(DateTime, default=datetime.datetime.utcnow)
    exit_time = Column(DateTime)
    status = Column(String, default="open")  # open/closed/cancelled
    recommendation_id = Column(Integer, ForeignKey("recommendations.id"))
    pnl = Column(Float)
    notes = Column(String)

class Recommendation(Base):
    __tablename__ = "recommendations"
    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String, nullable=False)
    asset_class = Column(String, nullable=False)
    action = Column(String, nullable=False)
    confidence = Column(Float)
    suggested_entry = Column(Float)
    stop_loss = Column(Float)
    take_profit = Column(Float)
    risk_reward_ratio = Column(Float)
    reasoning = Column(String)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    ai_output = Column(JSON)
    evaluation_id = Column(Integer, ForeignKey("evaluations.id"))
    trades = relationship("Trade", backref="recommendation")

class Evaluation(Base):
    __tablename__ = "evaluations"
    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String, nullable=False)
    asset_class = Column(String, nullable=False)
    recommendation_id = Column(Integer, ForeignKey("recommendations.id"))
    trade_id = Column(Integer, ForeignKey("trades.id"))
    result = Column(String)  # win/loss/breakeven
    pnl = Column(Float)
    notes = Column(String)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)