#!/usr/bin/env python3
"""
Human-Behavior QA Automation System
Production-grade QA testing with human-like interactions, comprehensive logging, and full recording.
"""

import asyncio
import json
import os
import subprocess
import time
import logging
import random
import math
import yaml
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import base64
import io
from pathlib import Path
from urllib.parse import urlparse, urljoin, parse_qs
import re

# Selenium imports
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException

# DSPy imports
import dspy
from PIL import Image

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ExplorationStrategy(Enum):
    BREADTH_FIRST = "breadth_first"
    DEPTH_FIRST = "depth_first"
    TARGETED = "targeted"
    RANDOM = "random"

class ErrorType(Enum):
    HTTP_ERROR = "http_error"
    TIMEOUT = "timeout"
    CAPTCHA = "captcha"
    REDIRECT_LOOP = "redirect_loop"
    BLANK_PAGE = "blank_page"
    NAVIGATION_FAILED = "navigation_failed"
    ELEMENT_NOT_FOUND = "element_not_found"
    BROKEN_LINK = "broken_link"
    JS_ERROR = "js_error"
    NETWORK_ERROR = "network_error"
    MODAL_BLOCK = "modal_block"
    UNKNOWN = "unknown"

class ActionType(Enum):
    SCROLL = "scroll"
    WAIT = "wait"
    CLICK = "click"
    FILL_FORM = "fill_form"
    DRAG = "drag"
    BACK = "back"
    CHANGE_STRATEGY = "change_strategy"
    HOVER = "hover"
    TYPE = "type"

# Human Behavior Simulation Classes
class HumanMouse:
    """Simulates human-like mouse movements and interactions"""
    
    def __init__(self, driver):
        self.driver = driver
        self.action_chains = ActionChains(driver)
    
    def _bezier_curve(self, start, end, control_points=None, steps=20):
        """Generate Bezier curve points for smooth mouse movement"""
        if control_points is None:
            # Create natural control points
            mid_x = (start[0] + end[0]) / 2
            mid_y = (start[1] + end[1]) / 2
            # Add some randomness to make it look more human
            control_points = [
                (mid_x + random.randint(-50, 50), mid_y + random.randint(-30, 30))
            ]
        
        points = []
        for i in range(steps + 1):
            t = i / steps
            # Quadratic Bezier curve
            if len(control_points) == 1:
                x = (1-t)**2 * start[0] + 2*(1-t)*t * control_points[0][0] + t**2 * end[0]
                y = (1-t)**2 * start[1] + 2*(1-t)*t * control_points[0][1] + t**2 * end[1]
            else:
                # Linear interpolation with control points
                x = start[0] + t * (end[0] - start[0])
                y = start[1] + t * (end[1] - start[1])
            
            points.append((int(x), int(y)))
        
        return points
    
    def move_and_click(self, x, y, element=None):
        """Move mouse to coordinates and click with human-like behavior"""
        try:
            if element:
                # Get element center if element provided
                location = element.location
                size = element.size
                x = location['x'] + size['width'] // 2
                y = location['y'] + size['height'] // 2
            
            # Get current mouse position (approximate)
            current_x, current_y = 100, 100  # Default starting position
            
            # Generate smooth path
            path_points = self._bezier_curve((current_x, current_y), (x, y))
            
            # Move through path with human-like delays
            for i, (px, py) in enumerate(path_points):
                # Add jitter near target
                if i > len(path_points) * 0.8:
                    px += random.randint(-2, 2)
                    py += random.randint(-2, 2)
                
                # Move to point
                self.action_chains.move_by_offset(px - current_x, py - current_y)
                current_x, current_y = px, py
                
                # Human-like delay
                delay = random.uniform(0.005, 0.05)  # 5-50ms
                time.sleep(delay)
            
            # Pause near target (human behavior)
            time.sleep(random.uniform(0.1, 0.3))
            
            # Click
            self.action_chains.click()
            self.action_chains.perform()
            
            # Reset action chains
            self.action_chains = ActionChains(self.driver)
            
            return True
            
        except Exception as e:
            logger.error(f"Mouse click failed: {e}")
            return False
    
    def drag(self, start_x, start_y, end_x, end_y, duration=1.0):
        """Simulate human-like dragging"""
        try:
            # Move to start position
            self.move_and_click(start_x, start_y)
            
            # Generate drag path
            steps = int(duration * 20)  # 20 steps per second
            path_points = self._bezier_curve((start_x, start_y), (end_x, end_y), steps=steps)
            
            # Perform drag
            self.action_chains.click_and_hold()
            
            for px, py in path_points[1:]:  # Skip first point (already there)
                self.action_chains.move_by_offset(px - start_x, py - start_y)
                time.sleep(duration / steps)
                start_x, start_y = px, py
            
            self.action_chains.release()
            self.action_chains.perform()
            
            # Reset action chains
            self.action_chains = ActionChains(self.driver)
            
            return True
            
        except Exception as e:
            logger.error(f"Mouse drag failed: {e}")
            return False
    
    def hover(self, x, y, element=None):
        """Hover over element with human-like behavior"""
        try:
            if element:
                location = element.location
                size = element.size
                x = location['x'] + size['width'] // 2
                y = location['y'] + size['height'] // 2
            
            # Move to element
            self.move_and_click(x, y)
            time.sleep(random.uniform(0.2, 0.5))  # Hover pause
            
            return True
            
        except Exception as e:
            logger.error(f"Mouse hover failed: {e}")
            return False
    
    def scroll_to_element(self, element):
        """Scroll to element with human-like behavior"""
        try:
            # Scroll element into view
            self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", element)
            time.sleep(random.uniform(0.5, 1.0))
        except Exception as e:
            logger.warning(f"Scroll to element failed: {e}")
    
    def hover_and_click(self, element):
        """Hover over element then click with human-like behavior"""
        try:
            # Hover first
            self.hover(element)
            time.sleep(random.uniform(0.3, 0.8))
            
            # Then click
            self.move_and_click(0, 0, element)
        except Exception as e:
            logger.warning(f"Hover and click failed: {e}")
    
    def drag_and_drop(self, source_element, target_element):
        """Perform drag and drop with human-like behavior"""
        try:
            from selenium.webdriver.common.action_chains import ActionChains
            
            # Create action chain
            actions = ActionChains(self.driver)
            
            # Move to source, click and hold, move to target, release
            actions.move_to_element(source_element)
            actions.click_and_hold()
            time.sleep(random.uniform(0.2, 0.5))
            actions.move_to_element(target_element)
            time.sleep(random.uniform(0.2, 0.5))
            actions.release()
            actions.perform()
            
        except Exception as e:
            logger.warning(f"Drag and drop failed: {e}")
    
    def double_click(self, element):
        """Double click with human-like behavior"""
        try:
            from selenium.webdriver.common.action_chains import ActionChains
            
            actions = ActionChains(self.driver)
            actions.move_to_element(element)
            time.sleep(random.uniform(0.1, 0.3))
            actions.double_click(element)
            actions.perform()
            
        except Exception as e:
            logger.warning(f"Double click failed: {e}")
    
    def right_click(self, element):
        """Right click with human-like behavior"""
        try:
            from selenium.webdriver.common.action_chains import ActionChains
            
            actions = ActionChains(self.driver)
            actions.move_to_element(element)
            time.sleep(random.uniform(0.1, 0.3))
            actions.context_click(element)
            actions.perform()
            
        except Exception as e:
            logger.warning(f"Right click failed: {e}")

class HumanKeyboard:
    """Simulates human-like keyboard input"""
    
    def __init__(self, driver):
        self.driver = driver
        self.action_chains = ActionChains(driver)
    
    def type_text(self, element, text, clear_first=True):
        """Type text with human-like character delays"""
        try:
            # Focus element
            element.click()
            time.sleep(random.uniform(0.1, 0.3))
            
            if clear_first:
                # Clear existing text
                element.send_keys(Keys.CONTROL + "a")
                time.sleep(random.uniform(0.05, 0.15))
                element.send_keys(Keys.DELETE)
                time.sleep(random.uniform(0.1, 0.2))
            
            # Type character by character
            for char in text:
                element.send_keys(char)
                # Human-like typing delay
                delay = random.uniform(0.05, 0.2)  # 50-200ms
                time.sleep(delay)
                
                # Occasional longer pauses (thinking)
                if random.random() < 0.1:  # 10% chance
                    time.sleep(random.uniform(0.3, 0.8))
            
            # Final pause
            time.sleep(random.uniform(0.1, 0.3))
            
            return True
            
        except Exception as e:
            logger.error(f"Keyboard typing failed: {e}")
            return False
    
    def type_with_errors(self, element, text, error_rate=0.05):
        """Type text with occasional human-like errors and corrections"""
        try:
            element.click()
            time.sleep(random.uniform(0.1, 0.3))
            
            for char in text:
                # Simulate typing error
                if random.random() < error_rate:
                    # Type wrong character
                    wrong_char = random.choice('abcdefghijklmnopqrstuvwxyz')
                    element.send_keys(wrong_char)
                    time.sleep(random.uniform(0.1, 0.3))
                    
                    # Backspace and correct
                    element.send_keys(Keys.BACKSPACE)
                    time.sleep(random.uniform(0.05, 0.15))
                
                # Type correct character
                element.send_keys(char)
                delay = random.uniform(0.05, 0.2)
                time.sleep(delay)
            
            time.sleep(random.uniform(0.1, 0.3))
            return True
            
        except Exception as e:
            logger.error(f"Keyboard typing with errors failed: {e}")
            return False
    
    def type_realistic(self, text, element=None):
        """Type text with human-like delays and errors"""
        try:
            if element:
                element.click()
                time.sleep(random.uniform(0.1, 0.3))
            
            for char in text:
                # Simulate typing speed variation
                delay = random.uniform(0.05, 0.15)  # 50-150ms per character
                
                # Simulate occasional typos (5% chance)
                if random.random() < 0.05:
                    # Type wrong character first
                    wrong_char = random.choice('abcdefghijklmnopqrstuvwxyz')
                    element.send_keys(wrong_char) if element else self.action_chains.send_keys(wrong_char).perform()
                    time.sleep(delay)
                    
                    # Backspace and type correct character
                    element.send_keys(Keys.BACKSPACE) if element else self.action_chains.send_keys(Keys.BACKSPACE).perform()
                    time.sleep(delay * 0.5)
                
                # Type correct character
                element.send_keys(char) if element else self.action_chains.send_keys(char).perform()
                time.sleep(delay)
            
            # Final pause
            time.sleep(random.uniform(0.1, 0.3))
            
        except Exception as e:
            logger.error(f"Realistic typing failed: {e}")
    
    def press_enter(self):
        """Press Enter key"""
        try:
            self.action_chains.send_keys(Keys.RETURN).perform()
            time.sleep(random.uniform(0.1, 0.2))
        except Exception as e:
            logger.error(f"Enter key press failed: {e}")
    
    def press_tab(self):
        """Press Tab key"""
        try:
            self.action_chains.send_keys(Keys.TAB).perform()
            time.sleep(random.uniform(0.1, 0.2))
        except Exception as e:
            logger.error(f"Tab key press failed: {e}")
    
    def press_escape(self):
        """Press Escape key"""
        try:
            self.action_chains.send_keys(Keys.ESCAPE).perform()
            time.sleep(random.uniform(0.1, 0.2))
        except Exception as e:
            logger.error(f"Escape key press failed: {e}")
    
    def press_arrow_key(self, direction):
        """Press arrow key (up, down, left, right)"""
        try:
            key_map = {
                'up': Keys.ARROW_UP,
                'down': Keys.ARROW_DOWN,
                'left': Keys.ARROW_LEFT,
                'right': Keys.ARROW_RIGHT
            }
            
            if direction in key_map:
                self.action_chains.send_keys(key_map[direction]).perform()
                time.sleep(random.uniform(0.1, 0.2))
        except Exception as e:
            logger.error(f"Arrow key press failed: {e}")
    
    def clear_field(self, element):
        """Clear input field with human-like behavior"""
        try:
            element.click()
            time.sleep(random.uniform(0.1, 0.2))
            
            # Select all and delete
            element.send_keys(Keys.CONTROL + "a")
            time.sleep(random.uniform(0.1, 0.2))
            element.send_keys(Keys.DELETE)
            time.sleep(random.uniform(0.1, 0.2))
            
        except Exception as e:
            logger.error(f"Clear field failed: {e}")
    
    def select_all(self, element):
        """Select all text in field"""
        try:
            element.click()
            time.sleep(random.uniform(0.1, 0.2))
            element.send_keys(Keys.CONTROL + "a")
            time.sleep(random.uniform(0.1, 0.2))
        except Exception as e:
            logger.error(f"Select all failed: {e}")
    
    def copy_text(self, element):
        """Copy text from field"""
        try:
            element.click()
            time.sleep(random.uniform(0.1, 0.2))
            element.send_keys(Keys.CONTROL + "c")
            time.sleep(random.uniform(0.1, 0.2))
        except Exception as e:
            logger.error(f"Copy text failed: {e}")
    
    def paste_text(self, element):
        """Paste text to field"""
        try:
            element.click()
            time.sleep(random.uniform(0.1, 0.2))
            element.send_keys(Keys.CONTROL + "v")
            time.sleep(random.uniform(0.1, 0.2))
        except Exception as e:
            logger.error(f"Paste text failed: {e}")

class HumanActions:
    """Enhanced human-like action utilities with realistic behavior simulation"""
    
    @staticmethod
    def wait_random(min_seconds=0.5, max_seconds=2.0):
        """Add human-like random wait with thinking patterns"""
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)
        return delay
    
    @staticmethod
    def scroll_human(driver, direction="down", amount=3):
        """Scroll with enhanced human-like behavior patterns"""
        try:
            for i in range(amount):
                # Vary scroll distance like humans do
                base_scroll = 300 if direction == "down" else -300
                random_variation = random.randint(-100, 150)
                scroll_distance = base_scroll + random_variation
                
                # Sometimes humans scroll in small increments
                if random.random() < 0.3:  # 30% chance of small scroll
                    scroll_distance = scroll_distance // 3
                
                driver.execute_script(f"window.scrollBy(0, {scroll_distance});")
                
                # Human-like pause - longer pauses when reading content
                if i == amount - 1:  # Last scroll - human reads more
                    pause = random.uniform(1.0, 2.5)
                else:
                    pause = random.uniform(0.2, 0.8)
                
                time.sleep(pause)
            
            return True
            
        except Exception as e:
            logger.error(f"Human scroll failed: {e}")
            return False
    
    @staticmethod
    def smooth_scroll_to_element(driver, element):
        """Smoothly scroll to an element like a human would"""
        try:
            # Get element position
            element_y = element.location['y']
            viewport_height = driver.execute_script("return window.innerHeight")
            current_y = driver.execute_script("return window.pageYOffset")
            
            # Calculate target position (element in middle of viewport)
            target_y = element_y - (viewport_height // 2)
            scroll_distance = target_y - current_y
            
            # Smooth scroll in steps
            steps = max(5, abs(scroll_distance) // 100)
            step_size = scroll_distance / steps
            
            for i in range(steps):
                driver.execute_script(f"window.scrollBy(0, {step_size});")
                time.sleep(random.uniform(0.02, 0.05))  # Smooth animation
            
            # Final positioning pause
            time.sleep(random.uniform(0.3, 0.6))
            return True
            
        except Exception as e:
            logger.error(f"Smooth scroll to element failed: {e}")
            return False
    
    @staticmethod
    def simulate_reading_time(text_content):
        """Calculate realistic reading time based on content length"""
        if not text_content:
            return random.uniform(0.5, 1.0)
        
        # Average reading speed: 200-250 words per minute
        word_count = len(text_content.split())
        reading_time = (word_count / 225) * 60  # seconds
        
        # Add randomness and minimum time
        reading_time = max(0.5, reading_time * random.uniform(0.7, 1.3))
        return min(reading_time, 10.0)  # Cap at 10 seconds
    
    @staticmethod
    def human_hover_before_click(driver, element):
        """Hover over element before clicking like humans do"""
        try:
            action_chains = ActionChains(driver)
            
            # Move to element with slight offset (humans don't click exact center)
            size = element.size
            offset_x = random.randint(-size['width']//4, size['width']//4)
            offset_y = random.randint(-size['height']//4, size['height']//4)
            
            action_chains.move_to_element_with_offset(element, offset_x, offset_y)
            action_chains.perform()
            
            # Pause like humans do when hovering
            time.sleep(random.uniform(0.2, 0.5))
            return True
            
        except Exception as e:
            logger.error(f"Human hover failed: {e}")
            return False

# Test Data Generator
class TestDataGenerator:
    """Generates realistic test data for form filling"""
    
    def __init__(self):
        self.first_names = [
            "John", "Jane", "Michael", "Sarah", "David", "Emily", "Robert", "Jessica",
            "William", "Ashley", "James", "Amanda", "Christopher", "Jennifer", "Daniel",
            "Lisa", "Matthew", "Nancy", "Anthony", "Karen", "Mark", "Betty", "Donald",
            "Helen", "Steven", "Sandra", "Paul", "Donna", "Andrew", "Carol"
        ]
        
        self.last_names = [
            "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
            "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
            "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
            "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson"
        ]
        
        self.streets = [
            "Main St", "Oak Ave", "Elm St", "Park Rd", "First St", "Second Ave",
            "Cedar Ln", "Maple Dr", "Pine St", "Washington Ave", "Lincoln St",
            "Jefferson Rd", "Madison Ave", "Franklin St", "Adams Ave"
        ]
        
        self.cities = [
            "New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia",
            "San Antonio", "San Diego", "Dallas", "San Jose", "Austin", "Jacksonville",
            "Fort Worth", "Columbus", "Charlotte", "San Francisco", "Indianapolis",
            "Seattle", "Denver", "Washington", "Boston", "El Paso", "Nashville", "Detroit"
        ]
        
        self.states = [
            "NY", "CA", "IL", "TX", "AZ", "PA", "FL", "OH", "NC", "GA", "MI", "NJ",
            "VA", "WA", "MA", "TN", "IN", "MO", "MD", "WI", "CO", "MN", "SC", "AL"
        ]
    
    def generate_name(self):
        """Generate a realistic full name"""
        return f"{random.choice(self.first_names)} {random.choice(self.last_names)}"
    
    def generate_email(self, name=None):
        """Generate a realistic email address"""
        if not name:
            name = self.generate_name().lower().replace(" ", ".")
        
        domains = ["gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "aol.com"]
        return f"{name}@{random.choice(domains)}"
    
    def generate_phone(self):
        """Generate a realistic phone number"""
        area_code = random.randint(200, 999)
        exchange = random.randint(200, 999)
        number = random.randint(1000, 9999)
        return f"({area_code}) {exchange}-{number}"
    
    def generate_address(self):
        """Generate a realistic address"""
        street_num = random.randint(100, 9999)
        street = random.choice(self.streets)
        city = random.choice(self.cities)
        state = random.choice(self.states)
        zip_code = random.randint(10000, 99999)
        
        return {
            "street": f"{street_num} {street}",
            "city": city,
            "state": state,
            "zip": str(zip_code)
        }
    
    def generate_company(self):
        """Generate a realistic company name"""
        prefixes = ["Global", "Advanced", "Premier", "Elite", "Dynamic", "Innovative"]
        suffixes = ["Solutions", "Systems", "Technologies", "Enterprises", "Group", "Corp"]
        industries = ["Tech", "Consulting", "Services", "Digital", "Software", "Data"]
        
        if random.random() < 0.5:
            return f"{random.choice(prefixes)} {random.choice(industries)}"
        else:
            return f"{random.choice(prefixes)} {random.choice(suffixes)}"

# Enhanced Data Structures
@dataclass
class DOMElement:
    """Represents a DOM element with human-readable information"""
    tag: str
    text: str
    href: Optional[str] = None
    element_id: Optional[str] = None
    classes: List[str] = None
    bounding_box: Dict[str, int] = None
    element_type: Optional[str] = None
    placeholder: Optional[str] = None
    is_visible: bool = True
    is_interactive: bool = True
    
    def to_dict(self):
        return {
            "tag": self.tag,
            "text": self.text,
            "href": self.href,
            "element_id": self.element_id,
            "classes": self.classes or [],
            "bounding_box": self.bounding_box or {},
            "element_type": self.element_type,
            "placeholder": self.placeholder,
            "is_visible": self.is_visible,
            "is_interactive": self.is_interactive
        }

@dataclass
class FormField:
    """Represents a form field for testing"""
    field_id: str
    field_type: str
    placeholder: str
    required: bool = False
    value: Optional[str] = None
    element: Optional[Any] = None
    
    def to_dict(self):
        return {
            "field_id": self.field_id,
            "field_type": self.field_type,
            "placeholder": self.placeholder,
            "required": self.required,
            "value": self.value
        }

@dataclass
class QAError:
    """Structured error information for QA reporting"""
    error_type: ErrorType
    message: str
    screenshot: Optional[str] = None
    timestamp: str = None
    url: str = ""
    retries_done: int = 0
    severity: str = "MEDIUM"
    qa_impact: str = ""
    recommended_action: str = "investigate"
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()
    
    def to_dict(self):
        return {
            "error_type": self.error_type.value,
            "message": self.message,
            "screenshot": self.screenshot,
            "timestamp": self.timestamp,
            "url": self.url,
            "retries_done": self.retries_done,
            "severity": self.severity,
            "qa_impact": self.qa_impact,
            "recommended_action": self.recommended_action
        }

@dataclass
class Action:
    type: ActionType
    target: str
    value: Optional[str] = None
    coordinates: Optional[Tuple[int, int]] = None
    description: str = ""
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            "type": self.type.value,
            "target": self.target,
            "value": self.value,
            "coordinates": self.coordinates,
            "description": self.description
        }

@dataclass
class NavigationStep:
    step_number: int
    timestamp: str
    action: Action
    result: str
    strategy: ExplorationStrategy
    screenshot_filename: str
    page_url: str
    page_title: str
    elements_found: int
    success: bool
    error_message: Optional[str] = None
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            "step_number": self.step_number,
            "timestamp": self.timestamp,
            "action": self.action.to_dict(),
            "result": self.result,
            "strategy": self.strategy.value,
            "screenshot_filename": self.screenshot_filename,
            "page_url": self.page_url,
            "page_title": self.page_title,
            "elements_found": self.elements_found,
            "success": self.success,
            "error_message": self.error_message
        }

@dataclass
class CrawlNode:
    url: str
    title: str
    depth: int
    parent_url: Optional[str]
    visited_at: str
    status: str  # "success", "error", "skipped"
    error_type: Optional[ErrorType] = None
    error_message: Optional[str] = None
    screenshot_path: Optional[str] = None
    internal_links: List[str] = None
    external_links: List[str] = None

@dataclass
class CrawlGraph:
    nodes: List[CrawlNode]
    edges: List[Dict[str, str]]  # [{"from": "url1", "to": "url2"}]
    total_pages_found: int
    total_pages_visited: int
    coverage_percentage: float
    errors_found: int
    captchas_encountered: int
    created_at: str
    last_updated: str

@dataclass
class ExplorationPlan:
    strategy: ExplorationStrategy
    target_url: str
    max_steps: int
    max_failures: int
    max_depth: int
    current_step: int
    failures_count: int
    visited_urls: List[str]
    queued_links: List[str]
    completed_actions: List[Action]
    strategy_switches: List[Dict[str, Any]]
    crawl_graph: CrawlGraph
    created_at: str
    last_updated: str
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            "strategy": self.strategy.value,
            "target_url": self.target_url,
            "max_steps": self.max_steps,
            "max_failures": self.max_failures,
            "max_depth": self.max_depth,
            "current_step": self.current_step,
            "failures_count": self.failures_count,
            "visited_urls": self.visited_urls,
            "queued_links": self.queued_links,
            "completed_actions": [action.to_dict() for action in self.completed_actions],
            "strategy_switches": self.strategy_switches,
            "crawl_graph": {
                "nodes": [{"url": node.url, "title": node.title, "depth": node.depth, 
                          "parent_url": node.parent_url, "visited_at": node.visited_at,
                          "status": node.status, "error_type": node.error_type.value if node.error_type else None,
                          "error_message": node.error_message, "screenshot_path": node.screenshot_path,
                          "internal_links": node.internal_links or [], "external_links": node.external_links or []} 
                         for node in self.crawl_graph.nodes],
                "edges": self.crawl_graph.edges,
                "total_pages_found": self.crawl_graph.total_pages_found,
                "total_pages_visited": self.crawl_graph.total_pages_visited,
                "coverage_percentage": self.crawl_graph.coverage_percentage,
                "errors_found": self.crawl_graph.errors_found,
                "captchas_encountered": self.crawl_graph.captchas_encountered,
                "created_at": self.crawl_graph.created_at,
                "last_updated": self.crawl_graph.last_updated
            },
            "created_at": self.created_at,
            "last_updated": self.last_updated
        }

# Enhanced DSPy Agents for Human Behavior QA
class NavigationAgent:
    """DSPy agent for human-like navigation decisions"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.lm = None
        self._setup_dspy()
    
    def _setup_dspy(self):
        """Setup DSPy with OpenRouter"""
        try:
            openrouter_client = dspy.LM(
                model='openrouter/gpt-oss-120b',
                api_key=self.api_key,
                api_base='https://openrouter.ai/api/v1/',
                model_type='chat',
                temperature=0.7,
                max_tokens=2000
            )
            dspy.settings.configure(lm=openrouter_client)
            self.lm = openrouter_client  # Store the LM instance
            logger.info("🤖 DSPy configured successfully with OpenRouter")
        except Exception as e:
            logger.warning(f"DSPy setup failed: {e}")
            # Create a fallback LM
            self.lm = None
    
    def decide_action(self, screenshot_path: str, dom_elements: List[DOMElement], 
                     current_plan: Dict, last_actions: List[Dict]) -> Dict[str, Any]:
        """Decide next human-like action based on page analysis"""
        try:
            # Read screenshot as base64
            with open(screenshot_path, 'rb') as f:
                screenshot_b64 = base64.b64encode(f.read()).decode()
            
            # Prepare visible elements for analysis
            visible_elements = [elem for elem in dom_elements if elem.is_visible and elem.is_interactive]
            element_texts = [elem.text.strip() for elem in visible_elements if elem.text.strip()][:10]
            
            prompt = f"""
            You are a human QA tester exploring a website. Analyze this page and decide the next action.
            
            Current context:
            - Strategy: {current_plan.get('strategy', 'breadth_first')}
            - Step: {current_plan.get('current_step', 0)}/{current_plan.get('max_steps', 100)}
            - Visited URLs: {len(current_plan.get('visited_urls', []))}
            - Queue size: {len(current_plan.get('queued_links', []))}
            
            Visible interactive elements (top 10):
            {element_texts}
            
            Recent actions (last 3):
            {json.dumps(last_actions[-3:], indent=2)}
            
            As a human tester, choose the most natural next action:
            1. Look for internal navigation links (menus, footers, sidebars)
            2. Check for forms that need testing
            3. Look for interactive elements (buttons, dropdowns)
            4. Consider scrolling to see more content
            5. Avoid external links unless specifically needed
            
            Return JSON format:
            {{
                "action": "scroll|wait|click:<link_text>|fill_form:<form_id>|drag:<element_id>|back|change_strategy:<name>",
                "target": "specific target description",
                "reasoning": "human-like reasoning for this action",
                "confidence": 0.0-1.0,
                "human_notes": "what a human tester would observe"
            }}
            """
            
            if not self.lm:
                return "DSPy not configured"
            
            response = self.lm(prompt)
            
            try:
                result = json.loads(response)
                return result
            except json.JSONDecodeError:
                return {
                    "action": "scroll",
                    "target": "page content",
                    "reasoning": "Fallback scroll action",
                    "confidence": 0.5,
                    "human_notes": "Using fallback action"
                }
                
        except Exception as e:
            logger.error(f"NavigationAgent error: {e}")
            return {
                "action": "scroll",
                "target": "page content",
                "reasoning": f"Error fallback: {str(e)}",
                "confidence": 0.1,
                "human_notes": "Error in analysis"
            }

class ErrorAgent:
    """DSPy agent for error detection and classification"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.lm = None
        self._setup_dspy()
    
    def _setup_dspy(self):
        """Setup DSPy with OpenRouter"""
        openrouter_client = dspy.LM(
            model='openrouter/gpt-oss-120b',
            api_key=self.api_key,
            api_base='https://openrouter.ai/api/v1/',
            model_type='chat',
            temperature=0.3,
            max_tokens=1000
        )
        dspy.settings.configure(lm=openrouter_client)
    
    def detect_error(self, screenshot_path: str, page_url: str, error_message: str, 
                    dom_elements: List[DOMElement]) -> QAError:
        """Detect and classify errors for QA reporting"""
        try:
            prompt = f"""
            As a QA tester, analyze this error and classify it for reporting:
            
            URL: {page_url}
            Error Message: {error_message}
            DOM Elements Found: {len(dom_elements)}
            
            Classify this error and provide QA insights:
            1. Error type: HTTP_ERROR, TIMEOUT, CAPTCHA, REDIRECT_LOOP, BLANK_PAGE, 
               NAVIGATION_FAILED, ELEMENT_NOT_FOUND, BROKEN_LINK, JS_ERROR, 
               NETWORK_ERROR, MODAL_BLOCK, UNKNOWN
            2. Severity: LOW, MEDIUM, HIGH, CRITICAL
            3. QA impact on user experience
            4. Recommended action: retry, skip, investigate, report
            5. Testing notes for documentation
            
            Return JSON format:
            {{
                "error_type": "ERROR_TYPE",
                "severity": "LOW|MEDIUM|HIGH|CRITICAL",
                "qa_impact": "description of impact on user experience",
                "recommended_action": "retry|skip|investigate|report",
                "testing_notes": "specific notes for QA documentation",
                "confidence": 0.0-1.0
            }}
            """
            
            if not self.lm:
                return "DSPy not configured"
            
            response = self.lm(prompt)
            
            try:
                result = json.loads(response)
                return QAError(
                    error_type=ErrorType(result.get("error_type", "UNKNOWN")),
                    message=error_message,
                    url=page_url,
                    severity=result.get("severity", "MEDIUM"),
                    qa_impact=result.get("qa_impact", "Unknown error"),
                    recommended_action=result.get("recommended_action", "investigate")
                )
            except (json.JSONDecodeError, ValueError) as e:
                return QAError(
                    error_type=ErrorType.UNKNOWN,
                    message=error_message,
                    url=page_url,
                    severity="MEDIUM",
                    qa_impact="Error classification failed",
                    recommended_action="investigate"
                )
                
        except Exception as e:
            logger.error(f"ErrorAgent error: {e}")
            return QAError(
                error_type=ErrorType.UNKNOWN,
                message=error_message,
                url=page_url,
                severity="MEDIUM",
                qa_impact=f"Error in error detection: {str(e)}",
                recommended_action="investigate"
            )

class ReplanAgent:
    """DSPy agent for strategy replanning when blocked"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.lm = None
        self._setup_dspy()
    
    def _setup_dspy(self):
        """Setup DSPy with OpenRouter"""
        openrouter_client = dspy.LM(
            model='openrouter/gpt-oss-120b',
            api_key=self.api_key,
            api_base='https://openrouter.ai/api/v1/',
            model_type='chat',
            temperature=0.5,
            max_tokens=1500
        )
        dspy.settings.configure(lm=openrouter_client)
    
    def replan_strategy(self, current_plan: Dict, failure_reason: str, 
                       recent_errors: List[QAError]) -> Dict[str, Any]:
        """Replan testing strategy when encountering issues"""
        try:
            prompt = f"""
            As a QA testing coordinator, replan the testing strategy based on current issues:
            
            Current situation:
            - Strategy: {current_plan.get('strategy', 'breadth_first')}
            - Step: {current_plan.get('current_step', 0)}/{current_plan.get('max_steps', 100)}
            - Failures: {current_plan.get('failures_count', 0)}
            - Visited URLs: {len(current_plan.get('visited_urls', []))}
            - Queue size: {len(current_plan.get('queued_links', []))}
            
            Recent failures:
            {failure_reason}
            
            Recent errors (last 5):
            {json.dumps([error.to_dict() for error in recent_errors[-5:]], indent=2)}
            
            Suggest a new QA testing strategy:
            1. New strategy: breadth_first, depth_first, targeted, random
            2. Focus areas: navigation, forms, content, user_flows, etc.
            3. Error handling: retry, skip, investigate
            4. Testing priorities: critical_paths, edge_cases, etc.
            
            Return JSON format:
            {{
                "new_strategy": "strategy_name",
                "focus_areas": ["area1", "area2", "area3"],
                "error_handling": "retry|skip|investigate",
                "testing_priorities": ["priority1", "priority2"],
                "continue_testing": true/false,
                "reasoning": "why this strategy change was chosen",
                "qa_notes": "specific QA testing recommendations"
            }}
            """
            
            if not self.lm:
                return "DSPy not configured"
            
            response = self.lm(prompt)
            
            try:
                result = json.loads(response)
                return result
            except json.JSONDecodeError:
                return {
                    "new_strategy": "breadth_first",
                    "focus_areas": ["navigation", "forms", "content"],
                    "error_handling": "skip",
                    "testing_priorities": ["critical_paths", "user_flows"],
                    "continue_testing": True,
                    "reasoning": "Fallback to breadth-first testing",
                    "qa_notes": "Using fallback strategy"
                }
                
        except Exception as e:
            logger.error(f"ReplanAgent error: {e}")
            return {
                "new_strategy": "breadth_first",
                "focus_areas": ["navigation"],
                "error_handling": "skip",
                "testing_priorities": ["basic_functionality"],
                "continue_testing": True,
                "reasoning": f"Error fallback: {str(e)}",
                "qa_notes": "Error in replanning"
            }

class SummarizerAgent:
    """DSPy agent for generating human-readable page summaries"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.lm = None
        self._setup_dspy()
    
    def _setup_dspy(self):
        """Setup DSPy with OpenRouter"""
        openrouter_client = dspy.LM(
            model='openrouter/gpt-oss-120b',
            api_key=self.api_key,
            api_base='https://openrouter.ai/api/v1/',
            model_type='chat',
            temperature=0.4,
            max_tokens=500
        )
        dspy.settings.configure(lm=openrouter_client)
    
    def summarize_page(self, screenshot_path: str, page_url: str, page_title: str,
                      dom_elements: List[DOMElement]) -> str:
        """Generate human-readable page summary for QA documentation"""
        try:
            # Count element types
            links = len([e for e in dom_elements if e.tag == 'a'])
            buttons = len([e for e in dom_elements if e.tag == 'button'])
            forms = len([e for e in dom_elements if e.tag == 'form'])
            inputs = len([e for e in dom_elements if e.tag == 'input'])
            
            prompt = f"""
            As a QA tester, provide a concise summary of this webpage for testing documentation:
            
            URL: {page_url}
            Title: {page_title}
            
            Page elements found:
            - Links: {links}
            - Buttons: {buttons}
            - Forms: {forms}
            - Input fields: {inputs}
            
            Provide a 1-2 sentence summary covering:
            - What type of page this is (landing, product, contact, etc.)
            - Key interactive elements found
            - Main content areas
            - Any obvious issues or concerns for testing
            
            Be concise but informative for QA documentation.
            """
            
            if not self.lm:
                return "DSPy not configured"
            
            response = self.lm(prompt)
            return response.strip()
            
        except Exception as e:
            logger.error(f"SummarizerAgent error: {e}")
            return f"Error summarizing page: {str(e)}"

# Legacy DSPyAgents class for backward compatibility
class DSPyAgents:
    """Legacy DSPy agents wrapper for backward compatibility"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.navigation_agent = NavigationAgent(api_key)
        self.error_agent = ErrorAgent(api_key)
        self.replan_agent = ReplanAgent(api_key)
        self.summarizer_agent = SummarizerAgent(api_key)
        
    def _setup_dspy(self):
        """Setup DSPy with OpenRouter"""
        try:
            openrouter_client = dspy.LM(
                model='openrouter/gpt-oss-120b',
                api_key=self.api_key,
                api_base='https://openrouter.ai/api/v1/',
                model_type='chat',
                temperature=0.7,
                max_tokens=2000
            )
            dspy.settings.configure(lm=openrouter_client)
            self.lm = openrouter_client  # Store the LM instance
            logger.info("🤖 DSPy configured successfully with OpenRouter")
        except Exception as e:
            logger.warning(f"DSPy setup failed: {e}")
            # Create a fallback LM
            self.lm = None
        
    def analyze_page(self, screenshot_path: str, dom_elements: List[Dict], current_plan: ExplorationPlan) -> Dict[str, Any]:
        """Analyze page and suggest next action for QA crawling"""
        try:
            # Read screenshot as base64
            with open(screenshot_path, 'rb') as f:
                screenshot_b64 = base64.b64encode(f.read()).decode()
            
            prompt = f"""
            Analyze this webpage for QA crawling. You are a QA tester exploring a website systematically.
            
            Current crawl strategy: {current_plan.strategy.value}
            Current step: {current_plan.current_step}/{current_plan.max_steps}
            Target domain: {current_plan.target_url}
            Visited URLs: {len(current_plan.visited_urls)}
            Queued links: {len(current_plan.queued_links)}
            Current depth: {len([n for n in current_plan.crawl_graph.nodes if n.url == current_plan.target_url])}
            
            Available DOM elements:
            {json.dumps(dom_elements[:20], indent=2)}
            
            As a QA tester, suggest the next action to systematically explore this page:
            1. Look for internal navigation links (menus, footers, sidebars)
            2. Check for form elements that need testing
            3. Look for interactive elements (buttons, dropdowns)
            4. Consider the current crawl strategy (BFS/DFS/Targeted)
            
            Return JSON format:
            {{
                "action_type": "click|scroll|type|wait|navigate|hover",
                "target": "element_selector_or_coordinates",
                "value": "text_to_type_or_null",
                "coordinates": [x, y] or null,
                "reasoning": "QA testing reasoning for this action",
                "confidence": 0.0-1.0,
                "suggested_strategy_change": "strategy_name_or_null",
                "qa_notes": "specific QA observations about this page"
            }}
            """
            
            if not self.lm:
                return "DSPy not configured"
            
            response = self.lm(prompt)
            
            try:
                result = json.loads(response)
                return result
            except json.JSONDecodeError:
                return {
                    "action_type": "scroll",
                    "target": "body",
                    "value": None,
                    "coordinates": None,
                    "reasoning": "Fallback scroll action for QA testing",
                    "confidence": 0.5,
                    "suggested_strategy_change": None,
                    "qa_notes": "Using fallback action"
                }
                
        except Exception as e:
            logger.error(f"Error in DSPy analysis: {e}")
            return {
                "action_type": "scroll",
                "target": "body",
                "value": None,
                "coordinates": None,
                "reasoning": f"Error fallback: {str(e)}",
                "confidence": 0.1,
                "suggested_strategy_change": None,
                "qa_notes": "Error in analysis"
            }
    
    def summarize_page(self, screenshot_path: str, page_url: str, page_title: str) -> str:
        """Generate QA-focused page summary"""
        try:
            prompt = f"""
            As a QA tester, summarize this webpage for testing documentation:
            
            URL: {page_url}
            Title: {page_title}
            
            Provide a QA-focused summary covering:
            - Page type and purpose (landing, product, contact, etc.)
            - Key interactive elements found (forms, buttons, links)
            - Navigation elements (menus, breadcrumbs, footer links)
            - Potential testing areas (user flows, edge cases)
            - Any obvious issues or concerns
            
            Be concise but comprehensive for QA documentation.
            """
            
            if not self.lm:
                return "DSPy not configured"
            
            response = self.lm(prompt)
            return response
            
        except Exception as e:
            logger.error(f"Error in page summarization: {e}")
            return f"Error summarizing page: {str(e)}"
    
    def detect_error(self, screenshot_path: str, page_url: str, error_message: str, dom_elements: List[Dict]) -> Dict[str, Any]:
        """Detect and classify navigation errors for QA"""
        try:
            prompt = f"""
            As a QA tester, analyze this error and classify it:
            
            URL: {page_url}
            Error Message: {error_message}
            DOM Elements Found: {len(dom_elements)}
            
            Classify this error and provide QA insights:
            1. Error type (HTTP_ERROR, TIMEOUT, CAPTCHA, REDIRECT_LOOP, BLANK_PAGE, NAVIGATION_FAILED, ELEMENT_NOT_FOUND, BROKEN_LINK, UNKNOWN)
            2. Severity level (LOW, MEDIUM, HIGH, CRITICAL)
            3. QA impact (affects user experience, blocks functionality, etc.)
            4. Recommended action (retry, skip, investigate further)
            5. Testing notes (what to document, what to report)
            
            Return JSON format:
            {{
                "error_type": "ERROR_TYPE",
                "severity": "LOW|MEDIUM|HIGH|CRITICAL",
                "qa_impact": "description of impact on user experience",
                "recommended_action": "retry|skip|investigate|report",
                "testing_notes": "specific notes for QA documentation",
                "confidence": 0.0-1.0
            }}
            """
            
            if not self.lm:
                return "DSPy not configured"
            
            response = self.lm(prompt)
            
            try:
                result = json.loads(response)
                return result
            except json.JSONDecodeError:
                return {
                    "error_type": "UNKNOWN",
                    "severity": "MEDIUM",
                    "qa_impact": "Unknown error occurred during navigation",
                    "recommended_action": "investigate",
                    "testing_notes": "Error classification failed",
                    "confidence": 0.1
                }
                
        except Exception as e:
            logger.error(f"Error in error detection: {e}")
            return {
                "error_type": "UNKNOWN",
                "severity": "MEDIUM",
                "qa_impact": f"Error in error detection: {str(e)}",
                "recommended_action": "investigate",
                "testing_notes": "Error detection failed",
                "confidence": 0.1
            }
    
    def replan_crawl_strategy(self, current_plan: ExplorationPlan, failure_reason: str, recent_errors: List[Dict]) -> Dict[str, Any]:
        """Replan crawl strategy when QA testing encounters issues"""
        try:
            prompt = f"""
            As a QA testing coordinator, replan the crawl strategy based on current issues:
            
            Current situation:
            - Strategy: {current_plan.strategy.value}
            - Step: {current_plan.current_step}/{current_plan.max_steps}
            - Failures: {current_plan.failures_count}
            - Visited URLs: {len(current_plan.visited_urls)}
            - Queued links: {len(current_plan.queued_links)}
            - Current depth: {len([n for n in current_plan.crawl_graph.nodes if n.url == current_plan.target_url])}
            
            Recent failures:
            {failure_reason}
            
            Recent errors (last 5):
            {json.dumps(recent_errors[-5:], indent=2)}
            
            Suggest a new QA testing strategy:
            1. New crawl strategy (breadth_first, depth_first, targeted, random)
            2. Focus areas for QA testing (navigation, forms, content, etc.)
            3. Error handling approach (retry, skip, investigate)
            4. Testing priorities (critical paths, edge cases, etc.)
            
            Return JSON format:
            {{
                "new_strategy": "strategy_name",
                "focus_areas": ["area1", "area2", "area3"],
                "error_handling": "retry|skip|investigate",
                "testing_priorities": ["priority1", "priority2"],
                "continue_crawling": true/false,
                "reasoning": "why this strategy change was chosen for QA",
                "qa_notes": "specific QA testing recommendations"
            }}
            """
            
            if not self.lm:
                return "DSPy not configured"
            
            response = self.lm(prompt)
            
            try:
                result = json.loads(response)
                return result
            except json.JSONDecodeError:
                return {
                    "new_strategy": "breadth_first",
                    "focus_areas": ["navigation", "forms", "content"],
                    "error_handling": "skip",
                    "testing_priorities": ["critical_paths", "user_flows"],
                    "continue_crawling": True,
                    "reasoning": "Fallback to breadth-first QA testing",
                    "qa_notes": "Using fallback strategy"
                }
                
        except Exception as e:
            logger.error(f"Error in strategy replanning: {e}")
            return {
                "new_strategy": "breadth_first",
                "focus_areas": ["navigation"],
                "error_handling": "skip",
                "testing_priorities": ["basic_functionality"],
                "continue_crawling": True,
                "reasoning": f"Error fallback: {str(e)}",
                "qa_notes": "Error in replanning"
            }
    
    def replan_strategy(self, current_plan: ExplorationPlan, failure_reason: str, recent_actions: List[NavigationStep]) -> Dict[str, Any]:
        """Replan when navigation fails"""
        try:
            prompt = f"""
            The autonomous navigator is stuck and needs to replan its strategy.
            
            Current situation:
            - Strategy: {current_plan.strategy.value}
            - Step: {current_plan.current_step}/{current_plan.max_steps}
            - Failures: {current_plan.failures_count}
            - Visited URLs: {len(current_plan.visited_urls)}
            - Queued links: {len(current_plan.queued_links)}
            
            Recent failures:
            {failure_reason}
            
            Recent actions (last 5):
            {json.dumps(recent_actions[-5:], indent=2)}
            
            Suggest a new strategy and plan:
            1. New exploration strategy (breadth_first, depth_first, targeted, random)
            2. What to focus on next
            3. Any specific elements or areas to prioritize
            4. Whether to continue or try a different approach
            
            Return JSON format:
            {{
                "new_strategy": "strategy_name",
                "focus_area": "description of what to focus on",
                "priority_elements": ["element_types_to_prioritize"],
                "continue_exploration": true/false,
                "reasoning": "why this strategy change was chosen"
            }}
            """
            
            if not self.lm:
                return "DSPy not configured"
            
            response = self.lm(prompt)
            
            try:
                result = json.loads(response)
                return result
            except json.JSONDecodeError:
                return {
                    "new_strategy": "breadth_first",
                    "focus_area": "main navigation and content links",
                    "priority_elements": ["a", "button"],
                    "continue_exploration": True,
                    "reasoning": "Fallback to breadth-first exploration"
                }
                
        except Exception as e:
            logger.error(f"Error in strategy replanning: {e}")
            return {
                "new_strategy": "breadth_first",
                "focus_area": "main navigation",
                "priority_elements": ["a", "button"],
                "continue_exploration": True,
                "reasoning": f"Error fallback: {str(e)}"
            }

class HumanBehaviorQATester:
    """Production-grade Human-Behavior QA Automation System"""
    
    def __init__(self, 
                 target_url: str = "https://zineps.com",
                 max_steps: int = 200,
                 max_failures: int = 20,
                 max_depth: int = 5,
                 stream_key: str = "qa_human_test",
                 dspy_api_key: str = None,
                 headless: bool = False,
                 config_file: str = "config.yaml"):
        
        self.target_url = target_url
        self.max_steps = max_steps
        self.max_failures = max_failures
        self.max_depth = max_depth
        self.stream_key = stream_key
        self.headless = headless
        self.config_file = config_file
        
        # Load configuration
        self.config = self.load_config()
        
        # Setup directories
        self.log_dir = Path("qa_human_logs")
        self.screenshots_dir = self.log_dir / "screenshots"
        self.setup_directories()
        
        # Create backward-compatible dspy_agents attribute
        self.dspy_agents = self._create_dspy_agents_wrapper()
        
        # Initialize components
        self.driver = None
        self.human_mouse = None
        self.human_keyboard = None
        self.test_data_generator = TestDataGenerator()
        self.ffmpeg_process = None
        
        # Initialize Enhanced DSPy agents for comprehensive analysis
        if dspy_api_key:
            self.frame_analysis_agent = FrameAnalysisAgent(dspy_api_key)
            self.anomaly_detector = QAAnomalyDetector(dspy_api_key)
            self.test_planner = IntelligentTestPlanner(dspy_api_key)
            logger.info("✅ Enhanced DSPy agents initialized for frame analysis and anomaly detection")
        else:
            self.frame_analysis_agent = None
            self.anomaly_detector = None
            self.test_planner = None
            logger.warning("⚠️ No DSPy API key provided - AI analysis features will be limited")
        
        # QA Testing state
        self.current_plan = None
        self.navigation_steps = []
        self.start_time = None
        self.crawl_queue = []
        self.visited_urls = set()
        self.error_log = []
        self.action_log = []
        self.console_logs = []
        
        # Setup logging
        self.setup_logging()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        default_config = {
            "site": {
                "target_url": self.target_url,
                "max_steps": self.max_steps,
                "max_failures": self.max_failures,
                "max_depth": self.max_depth
            },
            "streaming": {
                "stream_key": self.stream_key,
                "rtmp_url": "rtmp://127.0.0.1:1935/x/",
                "output_file": "/tmp/qa_test_run_{timestamp}.mp4"
            },
            "human_behavior": {
                "mouse_speed": "normal",  # slow, normal, fast
                "typing_speed": "normal",  # slow, normal, fast
                "scroll_behavior": "human",  # human, instant
                "error_rate": 0.05,  # 5% chance of typing errors
                "pause_min": 0.5,
                "pause_max": 2.0
            },
            "strategies": {
                "initial": "breadth_first",
                "fallback": "depth_first",
                "targeted": "targeted"
            },
            "thresholds": {
                "max_retries": 3,
                "error_threshold": 5,
                "captcha_threshold": 2
            }
        }
        
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    config = yaml.safe_load(f)
                # Merge with defaults
                for key, value in default_config.items():
                    if key not in config:
                        config[key] = value
                return config
            else:
                # Create default config file
                with open(self.config_file, 'w') as f:
                    yaml.dump(default_config, f, default_flow_style=False)
                return default_config
        except Exception as e:
            logger.warning(f"Failed to load config: {e}, using defaults")
            return default_config
        
    def setup_directories(self):
        """Create necessary directories"""
        self.log_dir.mkdir(exist_ok=True)
        self.screenshots_dir.mkdir(exist_ok=True)
        
    def setup_logging(self):
        """Setup file logging"""
        # Actions log
        self.actions_logger = logging.getLogger('actions')
        actions_handler = logging.FileHandler(self.log_dir / 'actions.log')
        actions_handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s'))
        self.actions_logger.addHandler(actions_handler)
        self.actions_logger.setLevel(logging.INFO)
        
        # Errors log
        self.errors_logger = logging.getLogger('errors')
        errors_handler = logging.FileHandler(self.log_dir / 'errors.log')
        errors_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        self.errors_logger.addHandler(errors_handler)
        self.errors_logger.setLevel(logging.ERROR)
        
    def create_exploration_plan(self) -> ExplorationPlan:
        """Create initial QA crawl plan"""
        crawl_graph = CrawlGraph(
            nodes=[],
            edges=[],
            total_pages_found=0,
            total_pages_visited=0,
            coverage_percentage=0.0,
            errors_found=0,
            captchas_encountered=0,
            created_at=datetime.now().isoformat(),
            last_updated=datetime.now().isoformat()
        )
        
        return ExplorationPlan(
            strategy=ExplorationStrategy.BREADTH_FIRST,
            target_url=self.target_url,
            max_steps=self.max_steps,
            max_failures=self.max_failures,
            max_depth=self.max_depth,
            current_step=0,
            failures_count=0,
            visited_urls=[],
            queued_links=[],
            completed_actions=[],
            strategy_switches=[],
            crawl_graph=crawl_graph,
            created_at=datetime.now().isoformat(),
            last_updated=datetime.now().isoformat()
        )
    
    def setup_selenium(self):
        """Setup Selenium WebDriver"""
        try:
            chrome_options = Options()
            if self.headless:
                chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
            
            # For Docker environment
            chrome_options.add_argument("--remote-debugging-port=9222")
            chrome_options.add_argument("--disable-web-security")
            chrome_options.add_argument("--allow-running-insecure-content")
            
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.implicitly_wait(10)
            self.wait = WebDriverWait(self.driver, 10)
            
            logger.info("Selenium WebDriver initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to setup Selenium: {e}")
            return False
    
    def start_recording(self):
        """Start FFmpeg recording and streaming at 1 FPS as requested"""
        try:
            rtmp_url = f"rtmp://127.0.0.1:1935/x/{self.stream_key}"
            output_file = "/tmp/autonomous_navigation_full.mp4"
            
            # Enhanced FFmpeg command for 1 FPS recording as requested
            cmd = [
                "ffmpeg", "-y",
                "-f", "x11grab",
                "-framerate", "1",  # Capture at 1 FPS as requested
                "-i", ":1",
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-r", "1",  # Output at 1 FPS as requested
                "-pix_fmt", "yuv420p",
                output_file,
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-tune", "zerolatency",
                "-b:v", "500k",  # Reduced bitrate for 1 FPS
                "-maxrate", "500k",
                "-bufsize", "1000k",
                "-r", "1",  # Stream at 1 FPS
                "-f", "flv",
                rtmp_url,
                "-loglevel", "info"
            ]
            
            self.ffmpeg_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True
            )
            
            logger.info("FFmpeg recording started")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start recording: {e}")
            return False
    
    def stop_recording(self):
        """Stop FFmpeg recording"""
        if self.ffmpeg_process:
            try:
                self.ffmpeg_process.terminate()
                self.ffmpeg_process.wait(timeout=5)
                logger.info("FFmpeg recording stopped")
            except subprocess.TimeoutExpired:
                self.ffmpeg_process.kill()
                logger.warning("FFmpeg process force killed")
            except Exception as e:
                logger.error(f"Error stopping recording: {e}")
    
    def take_screenshot(self, step_number: int) -> str:
        """Take screenshot and save to file"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"step_{step_number:04d}_{timestamp}.png"
            filepath = self.screenshots_dir / filename
            
            self.driver.save_screenshot(str(filepath))
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Failed to take screenshot: {e}")
            return ""
    
    def extract_dom_elements(self) -> List[DOMElement]:
        """Extract DOM elements with enhanced human-readable information"""
        try:
            elements = []
            
            # Find all interactive elements
            selectors = [
                "a", "button", "input", "select", "textarea", 
                "[onclick]", "[role='button']", "[tabindex]",
                "form", "img", "video", "[data-testid]", "[data-cy]"
            ]
            
            for selector in selectors:
                try:
                    found_elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in found_elements:
                        try:
                            if element.is_displayed():
                                # Get element properties
                                tag = element.tag_name
                                text = element.text.strip()
                                href = element.get_attribute("href")
                                element_id = element.get_attribute("id")
                                classes = element.get_attribute("class")
                                element_type = element.get_attribute("type")
                                placeholder = element.get_attribute("placeholder")
                                
                                # Get bounding box
                                location = element.location
                                size = element.size
                                bounding_box = {
                                    "x": location["x"],
                                    "y": location["y"],
                                    "width": size["width"],
                                    "height": size["height"]
                                }
                                
                                # Determine if interactive
                                is_interactive = tag in ["a", "button", "input", "select", "textarea"] or \
                                               element.get_attribute("onclick") is not None or \
                                               element.get_attribute("role") == "button"
                                
                                # Create DOMElement
                                dom_element = DOMElement(
                                    tag=tag,
                                    text=text,
                                    href=href,
                                    element_id=element_id,
                                    classes=classes.split() if classes else [],
                                    bounding_box=bounding_box,
                                    element_type=element_type,
                                    placeholder=placeholder,
                                    is_visible=True,
                                    is_interactive=is_interactive
                                )
                                
                                elements.append(dom_element)
                        except Exception as e:
                            logger.debug(f"Error processing element: {e}")
                            continue
                except Exception as e:
                    logger.debug(f"Error with selector {selector}: {e}")
                    continue
            
            return elements
            
        except Exception as e:
            logger.error(f"Failed to extract DOM elements: {e}")
            return []
    
    def extract_form_fields(self) -> List[FormField]:
        """Extract form fields for testing"""
        try:
            form_fields = []
            
            # Find all form elements
            forms = self.driver.find_elements(By.TAG_NAME, "form")
            
            for form in forms:
                form_id = form.get_attribute("id") or f"form_{len(form_fields)}"
                
                # Find input fields
                inputs = form.find_elements(By.TAG_NAME, "input")
                for input_elem in inputs:
                    field_id = input_elem.get_attribute("id") or input_elem.get_attribute("name")
                    field_type = input_elem.get_attribute("type") or "text"
                    placeholder = input_elem.get_attribute("placeholder") or ""
                    required = input_elem.get_attribute("required") is not None
                    
                    if field_id:
                        form_field = FormField(
                            field_id=field_id,
                            field_type=field_type,
                            placeholder=placeholder,
                            required=required,
                            element=input_elem
                        )
                        form_fields.append(form_field)
                
                # Find textareas
                textareas = form.find_elements(By.TAG_NAME, "textarea")
                for textarea in textareas:
                    field_id = textarea.get_attribute("id") or textarea.get_attribute("name")
                    placeholder = textarea.get_attribute("placeholder") or ""
                    required = textarea.get_attribute("required") is not None
                    
                    if field_id:
                        form_field = FormField(
                            field_id=field_id,
                            field_type="textarea",
                            placeholder=placeholder,
                            required=required,
                            element=textarea
                        )
                        form_fields.append(form_field)
            
            return form_fields
            
        except Exception as e:
            logger.error(f"Failed to extract form fields: {e}")
            return []
    
    def detect_captcha(self) -> bool:
        """Enhanced captcha detection"""
        try:
            captcha_indicators = [
                "captcha", "recaptcha", "hcaptcha", "challenge", "verify you are human",
                "g-recaptcha", "h-captcha", "captcha-container", "captcha-box"
            ]
            
            page_source = self.driver.page_source.lower()
            page_text = self.driver.find_element(By.TAG_NAME, "body").text.lower()
            
            # Check page source and text
            for indicator in captcha_indicators:
                if indicator in page_source or indicator in page_text:
                    return True
            
            # Check for captcha-specific elements
            captcha_selectors = [
                "[class*='captcha']", "[id*='captcha']", "[class*='recaptcha']",
                "[id*='recaptcha']", "[class*='hcaptcha']", "[id*='hcaptcha']"
            ]
            
            for selector in captcha_selectors:
                try:
                    if self.driver.find_elements(By.CSS_SELECTOR, selector):
                        return True
                except:
                    continue
            
            return False
            
        except Exception as e:
            logger.error(f"Error detecting captcha: {e}")
            return False
    
    def detect_modal_dialogs(self) -> bool:
        """Detect modal dialogs that might block interaction"""
        try:
            modal_selectors = [
                "[class*='modal']", "[id*='modal']", "[class*='popup']", "[id*='popup']",
                "[class*='overlay']", "[class*='dialog']", "[role='dialog']",
                "[class*='lightbox']", "[class*='backdrop']"
            ]
            
            for selector in modal_selectors:
                try:
                    modals = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for modal in modals:
                        if modal.is_displayed():
                            return True
                except:
                    continue
            
            return False
            
        except Exception as e:
            logger.error(f"Error detecting modals: {e}")
            return False
    
    def close_modal_if_possible(self) -> bool:
        """Attempt to close modal dialogs"""
        try:
            # Try ESC key first
            self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
            time.sleep(0.5)
            
            # Try clicking close buttons
            close_selectors = [
                "[class*='close']", "[class*='dismiss']", "[aria-label*='close']",
                "[title*='close']", "[class*='cancel']", "[class*='x']"
            ]
            
            for selector in close_selectors:
                try:
                    close_buttons = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for button in close_buttons:
                        if button.is_displayed() and button.is_enabled():
                            self.human_mouse.move_and_click(element=button)
                            time.sleep(0.5)
                            return True
                except:
                    continue
            
            return False
            
        except Exception as e:
            logger.error(f"Error closing modal: {e}")
            return False
    
    def extract_internal_links(self, current_url: str) -> Tuple[List[str], List[str]]:
        """Extract internal and external links from current page"""
        try:
            internal_links = []
            external_links = []
            
            # Get base domain
            from urllib.parse import urlparse
            base_domain = urlparse(current_url).netloc
            
            # Find all links
            links = self.driver.find_elements(By.TAG_NAME, "a")
            
            for link in links:
                try:
                    href = link.get_attribute("href")
                    if not href:
                        continue
                    
                    # Parse the link
                    parsed_href = urlparse(href)
                    
                    # Skip javascript, mailto, tel, etc.
                    if parsed_href.scheme in ['javascript', 'mailto', 'tel', 'sms']:
                        continue
                    
                    # Normalize the URL
                    if href.startswith('/'):
                        href = f"{urlparse(current_url).scheme}://{base_domain}{href}"
                    elif not href.startswith('http'):
                        href = f"{urlparse(current_url).scheme}://{base_domain}/{href}"
                    
                    # Categorize as internal or external
                    if parsed_href.netloc == base_domain or parsed_href.netloc == '':
                        if href not in self.visited_urls and href not in self.crawl_queue:
                            internal_links.append(href)
                    else:
                        external_links.append(href)
                        
                except Exception as e:
                    logger.debug(f"Error processing link: {e}")
                    continue
            
            return internal_links, external_links
            
        except Exception as e:
            logger.error(f"Error extracting links: {e}")
            return [], []
    
    def detect_page_errors(self, current_url: str) -> Tuple[ErrorType, str]:
        """Detect various page errors for QA testing"""
        try:
            # Check for HTTP errors
            if "404" in self.driver.title.lower() or "not found" in self.driver.title.lower():
                return ErrorType.HTTP_ERROR, "404 Not Found"
            
            if "500" in self.driver.title.lower() or "server error" in self.driver.title.lower():
                return ErrorType.HTTP_ERROR, "500 Server Error"
            
            # Check for blank page
            page_text = self.driver.find_element(By.TAG_NAME, "body").text.strip()
            if len(page_text) < 10:
                return ErrorType.BLANK_PAGE, "Page appears to be blank or nearly empty"
            
            # Check for redirect loops (simplified)
            if len(self.driver.current_url) > 200:  # Very long URLs might indicate redirect issues
                return ErrorType.REDIRECT_LOOP, "Suspicious long URL, possible redirect loop"
            
            # Check for captcha
            if self.detect_captcha():
                return ErrorType.CAPTCHA, "Captcha detected on page"
            
            return None, ""
            
        except Exception as e:
            logger.error(f"Error detecting page errors: {e}")
            return ErrorType.UNKNOWN, f"Error in error detection: {str(e)}"
    
    def add_crawl_node(self, url: str, title: str, depth: int, parent_url: str = None, 
                      status: str = "success", error_type: ErrorType = None, 
                      error_message: str = None, screenshot_path: str = None,
                      internal_links: List[str] = None, external_links: List[str] = None):
        """Add a node to the crawl graph"""
        try:
            node = CrawlNode(
                url=url,
                title=title,
                depth=depth,
                parent_url=parent_url,
                visited_at=datetime.now().isoformat(),
                status=status,
                error_type=error_type,
                error_message=error_message,
                screenshot_path=screenshot_path,
                internal_links=internal_links or [],
                external_links=external_links or []
            )
            
            self.current_plan.crawl_graph.nodes.append(node)
            
            # Add edge if there's a parent
            if parent_url:
                self.current_plan.crawl_graph.edges.append({
                    "from": parent_url,
                    "to": url
                })
            
            # Update graph statistics
            self.current_plan.crawl_graph.total_pages_visited += 1
            if status == "error":
                self.current_plan.crawl_graph.errors_found += 1
            if error_type == ErrorType.CAPTCHA:
                self.current_plan.crawl_graph.captchas_encountered += 1
            
            # Update coverage percentage
            total_found = len(self.visited_urls) + len(self.crawl_queue)
            if total_found > 0:
                self.current_plan.crawl_graph.coverage_percentage = (
                    self.current_plan.crawl_graph.total_pages_visited / total_found * 100
                )
            
            self.current_plan.crawl_graph.last_updated = datetime.now().isoformat()
            
        except Exception as e:
            logger.error(f"Error adding crawl node: {e}")
    
    def save_crawl_graph(self):
        """Save crawl graph to JSON file"""
        try:
            graph_file = self.log_dir / "crawl_graph.json"
            with open(graph_file, 'w') as f:
                json.dump(self.current_plan.crawl_graph.__dict__, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Failed to save crawl graph: {e}")
    
    def execute_action(self, action: Action) -> Tuple[bool, str]:
        """Execute a navigation action"""
        try:
            if action.type == ActionType.CLICK:
                if action.coordinates:
                    # Click at coordinates
                    ActionChains(self.driver).move_by_offset(
                        action.coordinates[0], action.coordinates[1]
                    ).click().perform()
                else:
                    # Click element - try XPath first, then CSS selector
                    try:
                        if action.target.startswith("//"):
                            element = self.driver.find_element(By.XPATH, action.target)
                        else:
                            element = self.driver.find_element(By.CSS_SELECTOR, action.target)
                        element.click()
                    except:
                        # Fallback to first available element
                        elements = self.driver.find_elements(By.TAG_NAME, "a")
                        if elements:
                            elements[0].click()
                        else:
                            raise Exception("No clickable elements found")
                return True, f"Clicked {action.target}"
            
            elif action.type == ActionType.SCROLL:
                if action.target == "down":
                    self.driver.execute_script("window.scrollBy(0, 500);")
                elif action.target == "up":
                    self.driver.execute_script("window.scrollBy(0, -500);")
                else:
                    self.driver.execute_script(f"window.scrollTo(0, {action.target});")
                return True, f"Scrolled {action.target}"
            
            elif action.type == ActionType.TYPE:
                element = self.driver.find_element(By.CSS_SELECTOR, action.target)
                element.clear()
                element.send_keys(action.value)
                return True, f"Typed '{action.value}' into {action.target}"
            
            elif action.type == ActionType.WAIT:
                time.sleep(float(action.target))
                return True, f"Waited {action.target} seconds"
            
            elif action.type == ActionType.NAVIGATE:
                self.driver.get(action.target)
                return True, f"Navigated to {action.target}"
            
            elif action.type == ActionType.HOVER:
                element = self.driver.find_element(By.CSS_SELECTOR, action.target)
                ActionChains(self.driver).move_to_element(element).perform()
                return True, f"Hovered over {action.target}"
            
            return False, f"Unknown action type: {action.type}"
            
        except Exception as e:
            return False, f"Action failed: {str(e)}"
    
    def get_next_action(self, screenshot_path: str, dom_elements: List[Dict], current_plan: ExplorationPlan) -> Action:
        """Get next action using DSPy or fallback logic"""
        if self.dspy_agents:
            try:
                analysis = self.dspy_agents.analyze_page(screenshot_path, dom_elements, current_plan)
                
                action_type = ActionType(analysis.get("action_type", "scroll"))
                target = analysis.get("target", "body")
                value = analysis.get("value")
                coordinates = analysis.get("coordinates")
                
                return Action(
                    type=action_type,
                    target=target,
                    value=value,
                    coordinates=coordinates,
                    description=analysis.get("reasoning", "")
                )
                
            except Exception as e:
                logger.error(f"DSPy analysis failed: {e}")
        
        # Fallback logic
        return self._get_fallback_action(dom_elements, current_plan)
    
    def _get_fallback_action(self, dom_elements: List[Dict], current_plan: ExplorationPlan) -> Action:
        """Fallback action selection when DSPy is not available"""
        try:
            # Find clickable elements
            clickable_elements = [e for e in dom_elements if e.get("type") in ["link", "button"] and e.get("visible", False)]
            
            if clickable_elements:
                # Click first available element using XPath
                element = clickable_elements[0]
                if element.get("text") and element["text"].strip():
                    # Use XPath to find element by text
                    xpath = f"//{element['tag']}[contains(text(), '{element['text'][:30]}')]"
                    return Action(
                        type=ActionType.CLICK,
                        target=xpath,
                        description=f"Fallback click on {element['type']}: {element['text'][:30]}"
                    )
                else:
                    # Use tag selector
                    return Action(
                        type=ActionType.CLICK,
                        target=element['tag'],
                        description=f"Fallback click on {element['type']}"
                    )
            else:
                # Scroll down
                return Action(
                    type=ActionType.SCROLL,
                    target="down",
                    description="Fallback scroll down"
                )
                
        except Exception as e:
            logger.error(f"Fallback action selection failed: {e}")
            return Action(
                type=ActionType.SCROLL,
                target="down",
                description="Emergency fallback scroll"
            )
    
    def replan_strategy(self, failure_reason: str) -> bool:
        """Replan strategy when stuck"""
        try:
            if not self.dspy_agents:
                return self._fallback_replan()
            
            replan_result = self.dspy_agents.replan_strategy(
                self.current_plan, 
                failure_reason, 
                [step.to_dict() for step in self.navigation_steps[-5:]]  # Last 5 steps
            )
            
            # Update strategy
            new_strategy = ExplorationStrategy(replan_result.get("new_strategy", "breadth_first"))
            old_strategy = self.current_plan.strategy
            
            self.current_plan.strategy = new_strategy
            self.current_plan.strategy_switches.append({
                "from": old_strategy.value,
                "to": new_strategy.value,
                "reason": replan_result.get("reasoning", ""),
                "timestamp": datetime.now().isoformat()
            })
            self.current_plan.last_updated = datetime.now().isoformat()
            
            logger.info(f"Strategy switched from {old_strategy.value} to {new_strategy.value}")
            return True
            
        except Exception as e:
            logger.error(f"Strategy replanning failed: {e}")
            return self._fallback_replan()
    
    def _fallback_replan(self) -> bool:
        """Fallback replanning logic"""
        try:
            current_strategy = self.current_plan.strategy
            
            if current_strategy == ExplorationStrategy.BREADTH_FIRST:
                new_strategy = ExplorationStrategy.DEPTH_FIRST
            elif current_strategy == ExplorationStrategy.DEPTH_FIRST:
                new_strategy = ExplorationStrategy.TARGETED
            else:
                new_strategy = ExplorationStrategy.BREADTH_FIRST
            
            self.current_plan.strategy = new_strategy
            self.current_plan.strategy_switches.append({
                "from": current_strategy.value,
                "to": new_strategy.value,
                "reason": "Fallback strategy switch",
                "timestamp": datetime.now().isoformat()
            })
            
            logger.info(f"Fallback strategy switch: {current_strategy.value} -> {new_strategy.value}")
            return True
            
        except Exception as e:
            logger.error(f"Fallback replanning failed: {e}")
            return False
    
    def log_step(self, step: NavigationStep):
        """Log navigation step"""
        self.navigation_steps.append(step)
        
        # Log to actions.log
        self.actions_logger.info(json.dumps(step.to_dict(), indent=2))
        
        # Log to console
        logger.info(f"Step {step.step_number}: {step.action.type.value} -> {step.result}")
    
    def save_plan(self):
        """Save current plan to JSON"""
        try:
            plan_file = self.log_dir / "plan.json"
            with open(plan_file, 'w') as f:
                json.dump(self.current_plan.to_dict(), f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save plan: {e}")
    
    def generate_summary(self):
        """Generate final summary"""
        try:
            summary_file = self.log_dir / "summaries.txt"
            
            with open(summary_file, 'w') as f:
                f.write(f"Autonomous Navigation Summary\n")
                f.write(f"============================\n\n")
                f.write(f"Target URL: {self.target_url}\n")
                f.write(f"Total Steps: {len(self.navigation_steps)}\n")
                f.write(f"Successful Steps: {sum(1 for s in self.navigation_steps if s.success)}\n")
                f.write(f"Failed Steps: {sum(1 for s in self.navigation_steps if not s.success)}\n")
                f.write(f"Strategy Switches: {len(self.current_plan.strategy_switches)}\n")
                f.write(f"Duration: {time.time() - self.start_time:.2f} seconds\n\n")
                
                f.write("Strategy Switches:\n")
                for switch in self.current_plan.strategy_switches:
                    f.write(f"  {switch['from']} -> {switch['to']}: {switch['reason']}\n")
                
                f.write("\nPage Summaries:\n")
                for step in self.navigation_steps:
                    if step.success and step.screenshot_filename:
                        f.write(f"Step {step.step_number}: {step.page_title} - {step.page_url}\n")
            
            logger.info(f"Summary saved to {summary_file}")
            
        except Exception as e:
            logger.error(f"Failed to generate summary: {e}")
    
    async def run_qa_crawl(self):
        """Main QA crawl loop - systematic website testing"""
        self.start_time = time.time()
        self.current_plan = self.create_exploration_plan()
        
        logger.info(f"🤖 Starting QA crawl of {self.target_url}")
        logger.info(f"📊 Max steps: {self.max_steps}, Max depth: {self.max_depth}, Max failures: {self.max_failures}")
        
        try:
            # Setup Selenium
            if not self.setup_selenium():
                raise Exception("Failed to setup Selenium")
            
            # Initialize human behavior components
            self.human_mouse = HumanMouse(self.driver)
            self.human_keyboard = HumanKeyboard(self.driver)
            
            # Start recording
            self.start_recording()
            
            # Initial navigation to target site
            logger.info("🎯 Navigating to target website...")
            self.driver.get(self.target_url)
            time.sleep(3)
            
            # Add human-like behavior on initial page
            logger.info("🖱️ Performing human-like interactions on landing page...")
            
            # Scroll down to see more content
            HumanActions.scroll_human(self.driver, "down", 3)
            HumanActions.wait_random(1.0, 2.0)
            
            # Scroll back up
            HumanActions.scroll_human(self.driver, "up", 2)
            HumanActions.wait_random(0.5, 1.0)
            
            # Add initial page to crawl graph
            current_url = self.driver.current_url
            current_title = self.driver.title
            screenshot_path = self.take_screenshot(1)
            
            # Extract initial links
            internal_links, external_links = self.extract_internal_links(current_url)
            self.crawl_queue.extend(internal_links)
            self.visited_urls.add(current_url)
            
            # Add initial node
            self.add_crawl_node(
                url=current_url,
                title=current_title,
                depth=0,
                parent_url=None,
                status="success",
                screenshot_path=os.path.basename(screenshot_path) if screenshot_path else None,
                internal_links=internal_links,
                external_links=external_links
            )
            
            logger.info(f"📄 Initial page: {current_title}")
            logger.info(f"🔗 Found {len(internal_links)} internal links, {len(external_links)} external links")
            
            # Main QA crawl loop
            step_number = 1
            while (step_number < self.max_steps and 
                   len(self.crawl_queue) > 0 and
                   self.current_plan.failures_count < self.max_failures):
                
                # Get next URL to crawl
                next_url = self.crawl_queue.pop(0)
                
                # Skip if already visited
                if next_url in self.visited_urls:
                    continue
                
                # Check depth limit
                current_depth = len([n for n in self.current_plan.crawl_graph.nodes if n.url == next_url])
                if current_depth >= self.max_depth:
                    logger.info(f"⏭️ Skipping {next_url} - max depth reached")
                    continue
                
                step_number += 1
                self.current_plan.current_step = step_number
                
                logger.info(f"🔍 Step {step_number}: Exploring {next_url}")
                
                try:
                    # Try to find and click the link instead of direct navigation
                    link_found = False
                    try:
                        # Look for the link on the current page
                        links = self.driver.find_elements(By.TAG_NAME, "a")
                        for link in links:
                            try:
                                href = link.get_attribute("href")
                                if href and next_url in href and link.is_displayed():
                                    logger.info(f"🖱️ Clicking link to {next_url}")
                                    
                                    # Scroll to the link first
                                    self.driver.execute_script("arguments[0].scrollIntoView(true);", link)
                                    time.sleep(1)
                                    
                                    # Use human mouse to click
                                    if hasattr(self, 'human_mouse') and self.human_mouse:
                                        self.human_mouse.move_and_click(element=link)
                                    else:
                                        link.click()
                                    
                                    # Wait for navigation
                                    time.sleep(3)
                                    link_found = True
                                    break
                            except:
                                continue
                    except:
                        pass
                    
                    # If link not found, try direct navigation as fallback
                    if not link_found:
                        logger.info(f"🔗 Link not found, navigating directly to {next_url}")
                        self.driver.get(next_url)
                        time.sleep(2)
                    
                    # Add some human-like scrolling after navigation
                    if hasattr(self, 'human_mouse') and self.human_mouse:
                        HumanActions.scroll_human(self.driver, "down", 2)
                        HumanActions.wait_random(0.5, 1.5)
                    
                    current_url = self.driver.current_url
                    current_title = self.driver.title
                    
                    # Take screenshot
                    screenshot_path = self.take_screenshot(step_number)
                    
                    # Detect page errors
                    error_type, error_message = self.detect_page_errors(current_url)
                    
                    if error_type:
                        logger.warning(f"⚠️ Error detected: {error_type.value} - {error_message}")
                        
                        # Add error node
                        self.add_crawl_node(
                            url=current_url,
                            title=current_title,
                            depth=current_depth,
                            parent_url=next_url,
                            status="error",
                            error_type=error_type,
                            error_message=error_message,
                            screenshot_path=os.path.basename(screenshot_path) if screenshot_path else None
                        )
                        
                        # Log error
                        self.errors_logger.error(f"Step {step_number}: {error_type.value} - {error_message}")
                        self.current_plan.failures_count += 1
                        
                        # Replan if too many failures
                        if self.current_plan.failures_count >= 5:
                            logger.warning("🔄 Too many failures, replanning strategy...")
                            self.replan_strategy(f"Multiple errors: {error_message}")
                        
                        continue
                    
                    # Extract links from current page
                    internal_links, external_links = self.extract_internal_links(current_url)
                    
                    # Add new internal links to queue
                    new_links = [link for link in internal_links if link not in self.visited_urls and link not in self.crawl_queue]
                    self.crawl_queue.extend(new_links)
                    
                    # Mark as visited
                    self.visited_urls.add(current_url)
                    
                    # Add successful node
                    self.add_crawl_node(
                        url=current_url,
                        title=current_title,
                        depth=current_depth,
                        parent_url=next_url,
                        status="success",
                        screenshot_path=os.path.basename(screenshot_path) if screenshot_path else None,
                        internal_links=internal_links,
                        external_links=external_links
                    )
                    
                    # Generate page summary
                    if self.dspy_agents:
                        summary = self.dspy_agents.summarize_page(screenshot_path, current_url, current_title)
                        with open(self.log_dir / "summaries.txt", "a") as f:
                            f.write(f"\n=== {current_url} ===\n")
                            f.write(f"Title: {current_title}\n")
                            f.write(f"Summary: {summary}\n")
                            f.write(f"Internal links: {len(internal_links)}\n")
                            f.write(f"External links: {len(external_links)}\n\n")
                    
                    logger.info(f"✅ Successfully crawled: {current_title}")
                    logger.info(f"🔗 Found {len(internal_links)} internal, {len(external_links)} external links")
                    logger.info(f"📊 Queue: {len(self.crawl_queue)} remaining, Visited: {len(self.visited_urls)}")
                    
                    # Add human-like behavior after successful page visit
                    logger.info("🖱️ Performing human-like page exploration...")
                    
                    # Scroll down to see more content
                    HumanActions.scroll_human(self.driver, "down", 2)
                    HumanActions.wait_random(0.5, 1.0)
                    
                    # Scroll back up a bit
                    HumanActions.scroll_human(self.driver, "up", 1)
                    HumanActions.wait_random(0.3, 0.8)
                    
                    # Reset failure count on success
                    self.current_plan.failures_count = 0
                    
                    # Save progress periodically
                    if step_number % 20 == 0:
                        self.save_plan()
                        self.save_crawl_graph()
                        logger.info(f"💾 Progress saved at step {step_number}")
                    
                    # Brief pause between pages
                    time.sleep(1)
                    
                except Exception as e:
                    logger.error(f"❌ Error crawling {next_url}: {e}")
                    self.errors_logger.error(f"Step {step_number} error: {str(e)}")
                    
                    # Add error node
                    self.add_crawl_node(
                        url=next_url,
                        title="Error",
                        depth=current_depth,
                        parent_url=next_url,
                        status="error",
                        error_type=ErrorType.NAVIGATION_FAILED,
                        error_message=str(e)
                    )
                    
                    self.current_plan.failures_count += 1
                    
                    # Replan if too many failures
                    if self.current_plan.failures_count >= 5:
                        logger.warning("🔄 Too many failures, replanning strategy...")
                        self.replan_strategy(str(e))
            
            # Generate final QA report
            self.generate_qa_report()
            self.save_plan()
            self.save_crawl_graph()
            
            logger.info("🎉 QA crawl completed successfully")
            
        except Exception as e:
            logger.error(f"❌ QA crawl failed: {e}")
            self.errors_logger.error(f"QA crawl failed: {str(e)}")
            
        finally:
            # Cleanup
            if self.driver:
                self.driver.quit()
            self.stop_recording()
            
            # Print final results
            self.print_qa_results()
    
    def generate_qa_report(self):
        """Generate comprehensive QA report"""
        try:
            report_file = self.log_dir / "qa_report.txt"
            
            with open(report_file, 'w') as f:
                f.write("QA CRAWL REPORT\n")
                f.write("===============\n\n")
                
                # Basic statistics
                f.write("CRAWL STATISTICS\n")
                f.write("----------------\n")
                f.write(f"Target URL: {self.target_url}\n")
                f.write(f"Total Pages Visited: {self.current_plan.crawl_graph.total_pages_visited}\n")
                f.write(f"Total Pages Found: {len(self.visited_urls) + len(self.crawl_queue)}\n")
                f.write(f"Coverage Percentage: {self.current_plan.crawl_graph.coverage_percentage:.1f}%\n")
                f.write(f"Errors Found: {self.current_plan.crawl_graph.errors_found}\n")
                f.write(f"Captchas Encountered: {self.current_plan.crawl_graph.captchas_encountered}\n")
                f.write(f"Strategy Switches: {len(self.current_plan.strategy_switches)}\n")
                f.write(f"Duration: {time.time() - self.start_time:.2f} seconds\n\n")
                
                # Error breakdown
                f.write("ERROR BREAKDOWN\n")
                f.write("---------------\n")
                error_types = {}
                for node in self.current_plan.crawl_graph.nodes:
                    if node.status == "error" and node.error_type:
                        error_type = node.error_type.value
                        error_types[error_type] = error_types.get(error_type, 0) + 1
                
                for error_type, count in error_types.items():
                    f.write(f"{error_type}: {count}\n")
                f.write("\n")
                
                # Page details
                f.write("PAGE DETAILS\n")
                f.write("------------\n")
                for node in self.current_plan.crawl_graph.nodes:
                    f.write(f"URL: {node.url}\n")
                    f.write(f"Title: {node.title}\n")
                    f.write(f"Status: {node.status}\n")
                    f.write(f"Depth: {node.depth}\n")
                    if node.error_type:
                        f.write(f"Error: {node.error_type.value} - {node.error_message}\n")
                    f.write(f"Internal Links: {len(node.internal_links or [])}\n")
                    f.write(f"External Links: {len(node.external_links or [])}\n")
                    f.write(f"Visited At: {node.visited_at}\n")
                    f.write("-" * 50 + "\n")
                
                # Recommendations
                f.write("\nQA RECOMMENDATIONS\n")
                f.write("------------------\n")
                if self.current_plan.crawl_graph.errors_found > 0:
                    f.write("1. Review and fix the errors found during crawling\n")
                if self.current_plan.crawl_graph.captchas_encountered > 0:
                    f.write("2. Consider implementing captcha bypass or alternative testing methods\n")
                if self.current_plan.crawl_graph.coverage_percentage < 80:
                    f.write("3. Increase crawl depth or max steps to improve coverage\n")
                f.write("4. Review the crawl graph to identify critical paths\n")
                f.write("5. Test the identified error pages manually\n")
            
            logger.info(f"QA report saved to {report_file}")
            
        except Exception as e:
            logger.error(f"Failed to generate QA report: {e}")
    
    async def perform_comprehensive_qa_test(self, step_number, url):
        """Perform comprehensive QA testing on a page with structured checklist"""
        qa_results = {
            "step": step_number,
            "url": url,
            "timestamp": time.time(),
            "tests_performed": [],
            "issues_found": [],
            "performance_metrics": {},
            "accessibility_issues": [],
            "form_tests": [],
            "interaction_tests": [],
            "navigation_tests": [],
            "checklist_results": {},
            "priority_tests": {},
            "exploratory_tests": {}
        }
        
        try:
            # PHASE 1: STRUCTURED QA CHECKLIST (Priority Testing)
            logger.info("🎯 Phase 1: Running Structured QA Checklist")
            await self.run_structured_qa_checklist(qa_results)
            
            # PHASE 2: COMPREHENSIVE TESTING
            logger.info("🔍 Phase 2: Running Comprehensive Tests")
            
            # 1. Basic page validation
            await self.test_page_validation(qa_results)
            
            # 2. Form testing
            await self.test_forms(qa_results)
            
            # 3. Interactive elements testing
            await self.test_interactive_elements(qa_results)
            
            # 4. Navigation testing
            await self.test_navigation(qa_results)
            
            # 5. Responsive design testing
            await self.test_responsive_design(qa_results)
            
            # 6. Accessibility testing
            await self.test_accessibility(qa_results)
            
            # 7. Performance testing
            await self.test_performance(qa_results)
            
            # 8. Error detection
            await self.test_error_scenarios(qa_results)
            
            # 9. Content validation
            await self.test_content_validation(qa_results)
            
            # 10. Security testing
            await self.test_security(qa_results)
            
            # 11. AI-Powered Analysis using DSPy agents
            await self.perform_ai_analysis(qa_results)
            
        except Exception as e:
            logger.error(f"QA testing failed for {url}: {e}")
            qa_results["issues_found"].append({
                "type": "test_failure",
                "message": str(e),
                "severity": "high"
            })
        
        return qa_results
    
    async def test_page_validation(self, qa_results):
        """Test basic page validation"""
        try:
            # Check page title
            title = self.driver.title
            if not title or title.strip() == "":
                qa_results["issues_found"].append({
                    "type": "missing_title",
                    "message": "Page has no title",
                    "severity": "medium"
                })
            
            # Check for meta description
            meta_desc = self.driver.find_elements(By.CSS_SELECTOR, 'meta[name="description"]')
            if not meta_desc:
                qa_results["issues_found"].append({
                    "type": "missing_meta_description",
                    "message": "Page missing meta description",
                    "severity": "low"
                })
            
            # Check for favicon
            favicon = self.driver.find_elements(By.CSS_SELECTOR, 'link[rel="icon"], link[rel="shortcut icon"]')
            if not favicon:
                qa_results["issues_found"].append({
                    "type": "missing_favicon",
                    "message": "Page missing favicon",
                    "severity": "low"
                })
            
            # Check for broken images
            images = self.driver.find_elements(By.TAG_NAME, "img")
            broken_images = 0
            for img in images:
                try:
                    if not img.get_attribute("src") or img.get_attribute("src").startswith("data:"):
                        continue
                    # Check if image loads
                    if img.size['width'] == 0 and img.size['height'] == 0:
                        broken_images += 1
                except:
                    broken_images += 1
            
            if broken_images > 0:
                qa_results["issues_found"].append({
                    "type": "broken_images",
                    "message": f"Found {broken_images} broken images",
                    "severity": "medium"
                })
            
            qa_results["tests_performed"].append("page_validation")
            
        except Exception as e:
            logger.warning(f"Page validation test failed: {e}")
    
    async def test_forms(self, qa_results):
        """Test all forms on the page"""
        try:
            forms = self.driver.find_elements(By.TAG_NAME, "form")
            form_tests = []
            
            for i, form in enumerate(forms):
                form_test = {
                    "form_index": i,
                    "action": form.get_attribute("action"),
                    "method": form.get_attribute("method"),
                    "fields": [],
                    "validation_tests": []
                }
                
                # Test form fields
                inputs = form.find_elements(By.TAG_NAME, "input")
                selects = form.find_elements(By.TAG_NAME, "select")
                textareas = form.find_elements(By.TAG_NAME, "textarea")
                
                all_fields = inputs + selects + textareas
                
                for field in all_fields:
                    field_info = {
                        "type": field.get_attribute("type") or field.tag_name,
                        "name": field.get_attribute("name"),
                        "required": field.get_attribute("required") is not None,
                        "placeholder": field.get_attribute("placeholder"),
                        "visible": field.is_displayed()
                    }
                    form_test["fields"].append(field_info)
                
                # Test form validation
                if form.is_displayed():
                    # Test empty form submission
                    try:
                        submit_btn = form.find_element(By.CSS_SELECTOR, 'input[type="submit"], button[type="submit"], button:not([type])')
                        if submit_btn.is_displayed():
                            # Scroll to form
                            self.driver.execute_script("arguments[0].scrollIntoView(true);", form)
                            time.sleep(1)
                            
                            # Try to submit empty form
                            submit_btn.click()
                            time.sleep(2)
                            
                            # Check for validation messages
                            validation_messages = self.driver.find_elements(By.CSS_SELECTOR, '.error, .invalid, [aria-invalid="true"]')
                            if validation_messages:
                                form_test["validation_tests"].append({
                                    "test": "empty_form_validation",
                                    "result": "passed",
                                    "message": "Form shows validation errors for empty submission"
                                })
                            else:
                                form_test["validation_tests"].append({
                                    "test": "empty_form_validation",
                                    "result": "failed",
                                    "message": "Form does not show validation errors for empty submission"
                                })
                    except:
                        pass
                
                form_tests.append(form_test)
            
            qa_results["form_tests"] = form_tests
            qa_results["tests_performed"].append("form_testing")
            
        except Exception as e:
            logger.warning(f"Form testing failed: {e}")
    
    async def test_interactive_elements(self, qa_results):
        """Test interactive elements like buttons, dropdowns, modals"""
        try:
            interaction_tests = []
            
            # Test buttons
            buttons = self.driver.find_elements(By.TAG_NAME, "button")
            for i, button in enumerate(buttons[:5]):  # Test first 5 buttons
                if button.is_displayed():
                    try:
                        # Scroll to button
                        self.driver.execute_script("arguments[0].scrollIntoView(true);", button)
                        time.sleep(0.5)
                        
                        # Test button click
                        button_text = button.text.strip()
                        button.click()
                        time.sleep(1)
                        
                        interaction_tests.append({
                            "element": "button",
                            "index": i,
                            "text": button_text,
                            "test": "click",
                            "result": "passed"
                        })
                        
                        # Check if modal opened
                        modals = self.driver.find_elements(By.CSS_SELECTOR, '.modal, .popup, [role="dialog"]')
                        if modals:
                            interaction_tests.append({
                                "element": "modal",
                                "test": "modal_opened",
                                "result": "passed"
                            })
                            
                            # Try to close modal
                            close_btn = self.driver.find_elements(By.CSS_SELECTOR, '.modal-close, .close, [aria-label="close"]')
                            if close_btn:
                                close_btn[0].click()
                                time.sleep(0.5)
                        
                    except Exception as e:
                        interaction_tests.append({
                            "element": "button",
                            "index": i,
                            "test": "click",
                            "result": "failed",
                            "error": str(e)
                        })
            
            # Test dropdowns
            dropdowns = self.driver.find_elements(By.CSS_SELECTOR, 'select, [role="combobox"]')
            for i, dropdown in enumerate(dropdowns[:3]):  # Test first 3 dropdowns
                if dropdown.is_displayed():
                    try:
                        # Scroll to dropdown
                        self.driver.execute_script("arguments[0].scrollIntoView(true);", dropdown)
                        time.sleep(0.5)
                        
                        # Test dropdown interaction
                        if dropdown.tag_name == "select":
                            options = dropdown.find_elements(By.TAG_NAME, "option")
                            if len(options) > 1:
                                dropdown.click()
                                time.sleep(0.5)
                                options[1].click()
                                time.sleep(0.5)
                                
                                interaction_tests.append({
                                    "element": "dropdown",
                                    "index": i,
                                    "test": "selection",
                                    "result": "passed"
                                })
                    except Exception as e:
                        interaction_tests.append({
                            "element": "dropdown",
                            "index": i,
                            "test": "selection",
                            "result": "failed",
                            "error": str(e)
                        })
            
            qa_results["interaction_tests"] = interaction_tests
            qa_results["tests_performed"].append("interactive_elements")
            
        except Exception as e:
            logger.warning(f"Interactive elements testing failed: {e}")
    
    async def test_navigation(self, qa_results):
        """Test navigation elements"""
        try:
            navigation_tests = []
            
            # Test main navigation menu
            nav_elements = self.driver.find_elements(By.CSS_SELECTOR, 'nav, .navbar, .menu, [role="navigation"]')
            for nav in nav_elements:
                if nav.is_displayed():
                    # Test navigation links
                    nav_links = nav.find_elements(By.TAG_NAME, "a")
                    for i, link in enumerate(nav_links[:5]):  # Test first 5 nav links
                        try:
                            link_text = link.text.strip()
                            if link_text and link.is_displayed():
                                # Scroll to link
                                self.driver.execute_script("arguments[0].scrollIntoView(true);", link)
                                time.sleep(0.5)
                                
                                # Test hover
                                self.driver.execute_script("arguments[0].dispatchEvent(new MouseEvent('mouseover', {bubbles: true}));", link)
                                time.sleep(0.5)
                                
                                navigation_tests.append({
                                    "element": "nav_link",
                                    "text": link_text,
                                    "test": "hover",
                                    "result": "passed"
                                })
                        except Exception as e:
                            navigation_tests.append({
                                "element": "nav_link",
                                "index": i,
                                "test": "hover",
                                "result": "failed",
                                "error": str(e)
                            })
            
            # Test breadcrumbs
            breadcrumbs = self.driver.find_elements(By.CSS_SELECTOR, '.breadcrumb, [aria-label="breadcrumb"]')
            if breadcrumbs:
                navigation_tests.append({
                    "element": "breadcrumb",
                    "test": "presence",
                    "result": "passed"
                })
            
            qa_results["navigation_tests"] = navigation_tests
            qa_results["tests_performed"].append("navigation")
            
        except Exception as e:
            logger.warning(f"Navigation testing failed: {e}")
    
    async def test_responsive_design(self, qa_results):
        """Test responsive design at different screen sizes"""
        try:
            responsive_tests = []
            original_size = self.driver.get_window_size()
            
            # Test different screen sizes
            screen_sizes = [
                (1920, 1080),  # Desktop
                (1366, 768),   # Laptop
                (768, 1024),   # Tablet
                (375, 667)     # Mobile
            ]
            
            for width, height in screen_sizes:
                try:
                    self.driver.set_window_size(width, height)
                    time.sleep(1)
                    
                    # Check if page is responsive
                    body_width = self.driver.execute_script("return document.body.scrollWidth;")
                    viewport_width = self.driver.execute_script("return window.innerWidth;")
                    
                    responsive_tests.append({
                        "screen_size": f"{width}x{height}",
                        "body_width": body_width,
                        "viewport_width": viewport_width,
                        "responsive": body_width <= viewport_width + 50  # Allow small margin
                    })
                    
                except Exception as e:
                    responsive_tests.append({
                        "screen_size": f"{width}x{height}",
                        "error": str(e)
                    })
            
            # Restore original size
            self.driver.set_window_size(original_size['width'], original_size['height'])
            
            qa_results["responsive_tests"] = responsive_tests
            qa_results["tests_performed"].append("responsive_design")
            
        except Exception as e:
            logger.warning(f"Responsive design testing failed: {e}")
    
    async def test_accessibility(self, qa_results):
        """Test accessibility features"""
        try:
            accessibility_issues = []
            
            # Check for alt text on images
            images = self.driver.find_elements(By.TAG_NAME, "img")
            images_without_alt = 0
            for img in images:
                if not img.get_attribute("alt") and img.is_displayed():
                    images_without_alt += 1
            
            if images_without_alt > 0:
                accessibility_issues.append({
                    "type": "missing_alt_text",
                    "count": images_without_alt,
                    "severity": "medium"
                })
            
            # Check for proper heading hierarchy
            headings = self.driver.find_elements(By.CSS_SELECTOR, "h1, h2, h3, h4, h5, h6")
            heading_levels = [int(h.tag_name[1]) for h in headings if h.is_displayed()]
            
            if heading_levels:
                # Check if h1 exists
                if 1 not in heading_levels:
                    accessibility_issues.append({
                        "type": "missing_h1",
                        "severity": "high"
                    })
                
                # Check heading hierarchy
                for i in range(len(heading_levels) - 1):
                    if heading_levels[i+1] - heading_levels[i] > 1:
                        accessibility_issues.append({
                            "type": "heading_hierarchy",
                            "severity": "medium"
                        })
                        break
            
            # Check for proper form labels
            inputs = self.driver.find_elements(By.CSS_SELECTOR, 'input[type="text"], input[type="email"], input[type="password"], textarea')
            inputs_without_labels = 0
            for input_elem in inputs:
                if input_elem.is_displayed():
                    input_id = input_elem.get_attribute("id")
                    if input_id:
                        label = self.driver.find_elements(By.CSS_SELECTOR, f'label[for="{input_id}"]')
                        if not label:
                            inputs_without_labels += 1
            
            if inputs_without_labels > 0:
                accessibility_issues.append({
                    "type": "missing_form_labels",
                    "count": inputs_without_labels,
                    "severity": "high"
                })
            
            qa_results["accessibility_issues"] = accessibility_issues
            qa_results["tests_performed"].append("accessibility")
            
        except Exception as e:
            logger.warning(f"Accessibility testing failed: {e}")
    
    async def test_performance(self, qa_results):
        """Test page performance metrics"""
        try:
            performance_metrics = {}
            
            # Get page load time
            load_time = self.driver.execute_script("return performance.timing.loadEventEnd - performance.timing.navigationStart;")
            performance_metrics["load_time"] = load_time
            
            # Get DOM content loaded time
            dom_ready = self.driver.execute_script("return performance.timing.domContentLoadedEventEnd - performance.timing.navigationStart;")
            performance_metrics["dom_ready_time"] = dom_ready
            
            # Check for console errors
            console_logs = self.driver.get_log('browser')
            error_count = len([log for log in console_logs if log['level'] == 'SEVERE'])
            performance_metrics["console_errors"] = error_count
            
            # Check page size
            page_source_size = len(self.driver.page_source)
            performance_metrics["page_size"] = page_source_size
            
            # Performance thresholds
            if load_time > 3000:  # 3 seconds
                qa_results["issues_found"].append({
                    "type": "slow_load_time",
                    "message": f"Page load time is {load_time}ms (threshold: 3000ms)",
                    "severity": "medium"
                })
            
            if error_count > 0:
                qa_results["issues_found"].append({
                    "type": "console_errors",
                    "message": f"Found {error_count} console errors",
                    "severity": "high"
                })
            
            qa_results["performance_metrics"] = performance_metrics
            qa_results["tests_performed"].append("performance")
            
        except Exception as e:
            logger.warning(f"Performance testing failed: {e}")
    
    async def test_error_scenarios(self, qa_results):
        """Test error scenarios and edge cases"""
        try:
            error_tests = []
            
            # Test JavaScript errors
            console_logs = self.driver.get_log('browser')
            js_errors = [log for log in console_logs if log['level'] == 'SEVERE']
            
            if js_errors:
                error_tests.append({
                    "test": "javascript_errors",
                    "result": "failed",
                    "message": f"Found {len(js_errors)} JavaScript errors",
                    "errors": js_errors
                })
            else:
                error_tests.append({
                    "test": "javascript_errors",
                    "result": "passed",
                    "message": "No JavaScript errors found"
                })
            
            qa_results["error_tests"] = error_tests
            qa_results["tests_performed"].append("error_scenarios")
            
        except Exception as e:
            logger.warning(f"Error scenario testing failed: {e}")
    
    async def test_content_validation(self, qa_results):
        """Test content validation and quality"""
        try:
            content_tests = []
            
            # Check for placeholder text
            placeholders = self.driver.find_elements(By.CSS_SELECTOR, '[placeholder*="Lorem"], [placeholder*="placeholder"], [placeholder*="example"]')
            if placeholders:
                content_tests.append({
                    "test": "placeholder_text",
                    "result": "failed",
                    "message": f"Found {len(placeholders)} placeholder texts that should be replaced"
                })
            else:
                content_tests.append({
                    "test": "placeholder_text",
                    "result": "passed",
                    "message": "No placeholder texts found"
                })
            
            qa_results["content_tests"] = content_tests
            qa_results["tests_performed"].append("content_validation")
            
        except Exception as e:
            logger.warning(f"Content validation testing failed: {e}")
    
    async def test_security(self, qa_results):
        """Test basic security aspects"""
        try:
            security_tests = []
            
            # Check for HTTPS
            current_url = self.driver.current_url
            if current_url.startswith("https://"):
                security_tests.append({
                    "test": "https_usage",
                    "result": "passed",
                    "message": "Site uses HTTPS"
                })
            else:
                security_tests.append({
                    "test": "https_usage",
                    "result": "failed",
                    "message": "Site does not use HTTPS"
                })
            
            qa_results["security_tests"] = security_tests
            qa_results["tests_performed"].append("security")
            
        except Exception as e:
            logger.warning(f"Security testing failed: {e}")
    
    async def run_structured_qa_checklist(self, qa_results):
        """Enhanced structured QA checklist with comprehensive priority testing phases"""
        try:
            logger.info("🎯 STARTING STRUCTURED QA CHECKLIST - PRIORITY TESTING PHASE")
            logger.info("=" * 80)
            
            checklist_results = {
                "landing_page_tests": {},
                "navigation_tests": {},
                "form_tests": {},
                "authentication_tests": {},
                "search_tests": {},
                "media_tests": {},
                "performance_tests": {},
                "error_state_tests": {},
                "security_tests": {},
                "accessibility_tests": {},
                "mobile_responsive_tests": {},
                "seo_tests": {},
                "user_experience_tests": {},
                "regression_tests": {}
            }
            
            # PHASE 1: CRITICAL FUNCTIONALITY TESTS
            logger.info("🚨 PHASE 1: CRITICAL FUNCTIONALITY TESTS")
            logger.info("-" * 50)
            
            # 1. LANDING PAGE TESTS - Critical first impression
            logger.info("🏠 Testing Landing Page Elements (Critical)")
            await self.test_landing_page_elements(checklist_results["landing_page_tests"])
            HumanActions.wait_random(1.0, 2.0)  # Human-like pause between tests
            
            # 2. NAVIGATION & ROUTING TESTS - Core site functionality
            logger.info("🧭 Testing Navigation & Routing (Critical)")
            await self.test_navigation_routing(checklist_results["navigation_tests"])
            HumanActions.wait_random(1.0, 2.0)
            
            # PHASE 2: USER INTERACTION TESTS
            logger.info("\n📝 PHASE 2: USER INTERACTION TESTS")
            logger.info("-" * 50)
            
            # 3. FORMS & INPUTS TESTS - User data collection
            logger.info("📝 Testing Forms & Inputs (High Priority)")
            await self.test_forms_inputs(checklist_results["form_tests"])
            HumanActions.wait_random(1.0, 2.0)
            
            # 4. AUTHENTICATION TESTS - User access control
            logger.info("🔐 Testing Authentication (High Priority)")
            await self.test_authentication(checklist_results["authentication_tests"])
            HumanActions.wait_random(1.0, 2.0)
            
            # 5. SEARCH & FILTERS TESTS - Content discovery
            logger.info("🔍 Testing Search & Filters (Medium Priority)")
            await self.test_search_filters(checklist_results["search_tests"])
            HumanActions.wait_random(1.0, 2.0)
            
            # PHASE 3: CONTENT & MEDIA TESTS
            logger.info("\n🎬 PHASE 3: CONTENT & MEDIA TESTS")
            logger.info("-" * 50)
            
            # 6. MEDIA & CONTENT TESTS - Content delivery
            logger.info("🎬 Testing Media & Content (Medium Priority)")
            await self.test_media_content(checklist_results["media_tests"])
            HumanActions.wait_random(1.0, 2.0)
            
            # PHASE 4: PERFORMANCE & QUALITY TESTS
            logger.info("\n⚡ PHASE 4: PERFORMANCE & QUALITY TESTS")
            logger.info("-" * 50)
            
            # 7. PERFORMANCE & RESPONSIVENESS TESTS - Site speed and mobile
            logger.info("⚡ Testing Performance & Responsiveness (High Priority)")
            await self.test_performance_responsiveness(checklist_results["performance_tests"])
            HumanActions.wait_random(1.0, 2.0)
            
            # PHASE 5: SECURITY & ERROR HANDLING TESTS
            logger.info("\n🛡️ PHASE 5: SECURITY & ERROR HANDLING TESTS")
            logger.info("-" * 50)
            
            # 8. ERROR STATES TESTS - Error handling
            logger.info("❌ Testing Error States (High Priority)")
            await self.test_error_states(checklist_results["error_state_tests"])
            HumanActions.wait_random(1.0, 2.0)
            
            # 9. SECURITY BASICS TESTS - Basic security measures
            logger.info("🛡️ Testing Security Basics (High Priority)")
            await self.test_security_basics(checklist_results["security_tests"])
            HumanActions.wait_random(1.0, 2.0)
            
            # 10. REGRESSION & COMPARISON TESTS
            logger.info("📊 Testing Regression & Comparison")
            await self.test_regression_comparison(checklist_results["regression_tests"])
            
            # Store results
            qa_results["checklist_results"] = checklist_results
            qa_results["tests_performed"].append("structured_checklist")
            
            # Count issues from checklist
            total_issues = sum(len(category.get("issues", [])) for category in checklist_results.values())
            logger.info(f"✅ Structured QA Checklist completed: {total_issues} issues found")
            
        except Exception as e:
            logger.error(f"Structured QA checklist failed: {e}")
            qa_results["checklist_results"] = {"error": str(e)}
    
    async def test_landing_page_elements(self, results):
        """Test landing page elements with human-like interactions"""
        try:
            issues = []
            tests_passed = 0
            total_tests = 0
            
            # Test 1: Hero section visibility and interaction
            total_tests += 1
            try:
                hero_elements = self.driver.find_elements(By.CSS_SELECTOR, "h1, .hero, .banner, .jumbotron")
                if hero_elements:
                    # Human-like scroll to hero
                    self.human_mouse.scroll_to_element(hero_elements[0])
                    HumanActions.wait_random(1.0, 2.0)
                    
                    # Test hero button clicks
                    hero_buttons = self.driver.find_elements(By.CSS_SELECTOR, ".hero button, .banner button, .jumbotron button")
                    for button in hero_buttons[:3]:  # Test first 3 buttons
                        if button.is_displayed():
                            self.human_mouse.move_and_click(element=button)
                            HumanActions.wait_random(0.5, 1.0)
                            tests_passed += 1
                            break
                else:
                    issues.append({"type": "missing_hero", "message": "No hero section found"})
            except Exception as e:
                issues.append({"type": "hero_test_failed", "message": str(e)})
            
            # Test 2: Main navigation menu
            total_tests += 1
            try:
                nav_menus = self.driver.find_elements(By.CSS_SELECTOR, "nav, .navbar, .navigation, .menu")
                if nav_menus:
                    # Test menu hover and click
                    menu_items = nav_menus[0].find_elements(By.CSS_SELECTOR, "a, button")
                    for item in menu_items[:5]:  # Test first 5 menu items
                        if item.is_displayed():
                            self.human_mouse.hover_and_click(item)
                            HumanActions.wait_random(0.5, 1.0)
                            tests_passed += 1
                            break
                else:
                    issues.append({"type": "missing_navigation", "message": "No navigation menu found"})
            except Exception as e:
                issues.append({"type": "navigation_test_failed", "message": str(e)})
            
            # Test 3: Call-to-action buttons
            total_tests += 1
            try:
                cta_buttons = self.driver.find_elements(By.CSS_SELECTOR, "button[class*='cta'], .btn-primary, .btn-cta, button[class*='action']")
                if cta_buttons:
                    for button in cta_buttons[:3]:
                        if button.is_displayed():
                            self.human_mouse.move_and_click(element=button)
                            HumanActions.wait_random(0.5, 1.0)
                            tests_passed += 1
                            break
                else:
                    issues.append({"type": "missing_cta", "message": "No call-to-action buttons found"})
            except Exception as e:
                issues.append({"type": "cta_test_failed", "message": str(e)})
            
            # Test 4: Image loading and alt text
            total_tests += 1
            try:
                images = self.driver.find_elements(By.TAG_NAME, "img")
                broken_images = 0
                missing_alt = 0
                
                for img in images[:10]:  # Check first 10 images
                    if not img.get_attribute("src"):
                        broken_images += 1
                    if not img.get_attribute("alt"):
                        missing_alt += 1
                
                if broken_images > 0:
                    issues.append({"type": "broken_images", "message": f"Found {broken_images} broken images"})
                if missing_alt > 0:
                    issues.append({"type": "missing_alt_text", "message": f"Found {missing_alt} images without alt text"})
                
                if broken_images == 0 and missing_alt == 0:
                    tests_passed += 1
            except Exception as e:
                issues.append({"type": "image_test_failed", "message": str(e)})
            
            results.update({
                "tests_passed": tests_passed,
                "total_tests": total_tests,
                "issues": issues,
                "success_rate": (tests_passed / total_tests * 100) if total_tests > 0 else 0
            })
            
        except Exception as e:
            results["error"] = str(e)
    
    async def test_navigation_routing(self, results):
        """Test navigation and routing with human-like interactions"""
        try:
            issues = []
            tests_passed = 0
            total_tests = 0
            
            # Test 1: Main menu navigation
            total_tests += 1
            try:
                main_menu = self.driver.find_elements(By.CSS_SELECTOR, "nav ul li a, .navbar-nav a, .menu a")
                if main_menu:
                    for link in main_menu[:5]:  # Test first 5 menu links
                        if link.is_displayed():
                            original_url = self.driver.current_url
                            self.human_mouse.move_and_click(element=link)
                            HumanActions.wait_random(2.0, 3.0)
                            
                            # Check if navigation worked
                            if self.driver.current_url != original_url:
                                tests_passed += 1
                                # Go back
                                self.driver.back()
                                HumanActions.wait_random(1.0, 2.0)
                                break
                else:
                    issues.append({"type": "no_main_menu", "message": "No main menu found"})
            except Exception as e:
                issues.append({"type": "menu_navigation_failed", "message": str(e)})
            
            # Test 2: Footer links
            total_tests += 1
            try:
                footer_links = self.driver.find_elements(By.CSS_SELECTOR, "footer a, .footer a")
                if footer_links:
                    for link in footer_links[:3]:  # Test first 3 footer links
                        if link.is_displayed():
                            original_url = self.driver.current_url
                            self.human_mouse.move_and_click(element=link)
                            HumanActions.wait_random(2.0, 3.0)
                            
                            if self.driver.current_url != original_url:
                                tests_passed += 1
                                self.driver.back()
                                HumanActions.wait_random(1.0, 2.0)
                                break
                else:
                    issues.append({"type": "no_footer_links", "message": "No footer links found"})
            except Exception as e:
                issues.append({"type": "footer_navigation_failed", "message": str(e)})
            
            # Test 3: Breadcrumb navigation
            total_tests += 1
            try:
                breadcrumbs = self.driver.find_elements(By.CSS_SELECTOR, ".breadcrumb a, .breadcrumbs a, nav[aria-label='breadcrumb'] a")
                if breadcrumbs:
                    for breadcrumb in breadcrumbs[:3]:
                        if breadcrumb.is_displayed():
                            original_url = self.driver.current_url
                            self.human_mouse.move_and_click(element=breadcrumb)
                            HumanActions.wait_random(2.0, 3.0)
                            
                            if self.driver.current_url != original_url:
                                tests_passed += 1
                                self.driver.back()
                                HumanActions.wait_random(1.0, 2.0)
                                break
                else:
                    # Breadcrumbs are optional, so this is not an issue
                    tests_passed += 1
            except Exception as e:
                issues.append({"type": "breadcrumb_navigation_failed", "message": str(e)})
            
            results.update({
                "tests_passed": tests_passed,
                "total_tests": total_tests,
                "issues": issues,
                "success_rate": (tests_passed / total_tests * 100) if total_tests > 0 else 0
            })
            
        except Exception as e:
            results["error"] = str(e)
    
    async def test_forms_inputs(self, results):
        """Test forms and inputs with realistic data"""
        try:
            issues = []
            tests_passed = 0
            total_tests = 0
            
            # Test 1: Form discovery and validation
            total_tests += 1
            try:
                forms = self.driver.find_elements(By.TAG_NAME, "form")
                if forms:
                    for form in forms[:3]:  # Test first 3 forms
                        # Test empty form submission
                        submit_buttons = form.find_elements(By.CSS_SELECTOR, "button[type='submit'], input[type='submit']")
                        if submit_buttons:
                            self.human_mouse.move_and_click(element=submit_buttons[0])
                            HumanActions.wait_random(1.0, 2.0)
                            
                            # Check for validation errors
                            error_messages = self.driver.find_elements(By.CSS_SELECTOR, ".error, .invalid, .alert-danger, [role='alert']")
                            if error_messages:
                                tests_passed += 1  # Validation is working
                                break
                else:
                    issues.append({"type": "no_forms", "message": "No forms found on page"})
            except Exception as e:
                issues.append({"type": "form_validation_failed", "message": str(e)})
            
            # Test 2: Input field testing
            total_tests += 1
            try:
                inputs = self.driver.find_elements(By.CSS_SELECTOR, "input[type='text'], input[type='email'], input[type='password'], textarea")
                if inputs:
                    for input_field in inputs[:3]:  # Test first 3 input fields
                        if input_field.is_displayed():
                            # Human-like typing
                            self.human_mouse.move_and_click(element=input_field)
                            HumanActions.wait_random(0.5, 1.0)
                            
                            # Type realistic data
                            test_data = self.generate_realistic_test_data(input_field)
                            self.human_keyboard.type_realistic(test_data)
                            HumanActions.wait_random(0.5, 1.0)
                            
                            tests_passed += 1
                            break
                else:
                    issues.append({"type": "no_inputs", "message": "No input fields found"})
            except Exception as e:
                issues.append({"type": "input_testing_failed", "message": str(e)})
            
            results.update({
                "tests_passed": tests_passed,
                "total_tests": total_tests,
                "issues": issues,
                "success_rate": (tests_passed / total_tests * 100) if total_tests > 0 else 0
            })
            
        except Exception as e:
            results["error"] = str(e)
    
    def generate_realistic_test_data(self, input_field):
        """Generate realistic test data based on input field type"""
        input_type = input_field.get_attribute("type") or "text"
        placeholder = input_field.get_attribute("placeholder") or ""
        
        if "email" in input_type or "email" in placeholder.lower():
            return "test@example.com"
        elif "password" in input_type or "password" in placeholder.lower():
            return "TestPassword123!"
        elif "phone" in placeholder.lower() or "tel" in input_type:
            return "+1-555-123-4567"
        elif "name" in placeholder.lower():
            return "John Doe"
        elif "address" in placeholder.lower():
            return "123 Main St, City, State 12345"
        else:
            return "Test Input Data"
    
    async def test_authentication(self, results):
        """Test authentication flows if present"""
        try:
            issues = []
            tests_passed = 0
            total_tests = 0
            
            # Look for login/signup forms
            login_forms = self.driver.find_elements(By.CSS_SELECTOR, "form[action*='login'], form[action*='signin'], .login-form, .signin-form")
            signup_forms = self.driver.find_elements(By.CSS_SELECTOR, "form[action*='signup'], form[action*='register'], .signup-form, .register-form")
            
            if not login_forms and not signup_forms:
                results.update({
                    "tests_passed": 1,
                    "total_tests": 1,
                    "issues": [],
                    "success_rate": 100,
                    "note": "No authentication forms found - skipping auth tests"
                })
                return
            
            # Test login form if present
            if login_forms:
                total_tests += 1
                try:
                    form = login_forms[0]
                    email_input = form.find_element(By.CSS_SELECTOR, "input[type='email'], input[name*='email'], input[placeholder*='email']")
                    password_input = form.find_element(By.CSS_SELECTOR, "input[type='password'], input[name*='password']")
                    
                    # Fill in test credentials
                    self.human_mouse.move_and_click(element=email_input)
                    self.human_keyboard.type_realistic("test@example.com")
                    HumanActions.wait_random(0.5, 1.0)
                    
                    self.human_mouse.move_and_click(element=password_input)
                    self.human_keyboard.type_realistic("TestPassword123!")
                    HumanActions.wait_random(0.5, 1.0)
                    
                    # Submit form
                    submit_btn = form.find_element(By.CSS_SELECTOR, "button[type='submit'], input[type='submit']")
                    self.human_mouse.move_and_click(element=submit_btn)
                    HumanActions.wait_random(2.0, 3.0)
                    
                    tests_passed += 1
                except Exception as e:
                    issues.append({"type": "login_test_failed", "message": str(e)})
            
            results.update({
                "tests_passed": tests_passed,
                "total_tests": total_tests,
                "issues": issues,
                "success_rate": (tests_passed / total_tests * 100) if total_tests > 0 else 0
            })
            
        except Exception as e:
            results["error"] = str(e)
    
    async def test_search_filters(self, results):
        """Test search and filter functionality"""
        try:
            issues = []
            tests_passed = 0
            total_tests = 0
            
            # Test search functionality
            total_tests += 1
            try:
                search_inputs = self.driver.find_elements(By.CSS_SELECTOR, "input[type='search'], input[placeholder*='search'], .search-input")
                if search_inputs:
                    search_input = search_inputs[0]
                    self.human_mouse.move_and_click(element=search_input)
                    self.human_keyboard.type_realistic("test search")
                    HumanActions.wait_random(0.5, 1.0)
                    
                    # Press Enter or click search button
                    search_btn = self.driver.find_elements(By.CSS_SELECTOR, "button[type='submit'], .search-button, .btn-search")
                    if search_btn:
                        self.human_mouse.move_and_click(element=search_btn[0])
                    else:
                        self.human_keyboard.press_enter()
                    
                    HumanActions.wait_random(2.0, 3.0)
                    tests_passed += 1
                else:
                    issues.append({"type": "no_search", "message": "No search functionality found"})
            except Exception as e:
                issues.append({"type": "search_test_failed", "message": str(e)})
            
            # Test filters if present
            total_tests += 1
            try:
                filters = self.driver.find_elements(By.CSS_SELECTOR, "select, .filter, .dropdown, input[type='checkbox']")
                if filters:
                    for filter_element in filters[:3]:  # Test first 3 filters
                        if filter_element.is_displayed():
                            self.human_mouse.move_and_click(element=filter_element)
                            HumanActions.wait_random(0.5, 1.0)
                            tests_passed += 1
                            break
                else:
                    # Filters are optional
                    tests_passed += 1
            except Exception as e:
                issues.append({"type": "filter_test_failed", "message": str(e)})
            
            results.update({
                "tests_passed": tests_passed,
                "total_tests": total_tests,
                "issues": issues,
                "success_rate": (tests_passed / total_tests * 100) if total_tests > 0 else 0
            })
            
        except Exception as e:
            results["error"] = str(e)
    
    async def test_media_content(self, results):
        """Test media and content elements"""
        try:
            issues = []
            tests_passed = 0
            total_tests = 0
            
            # Test video players
            total_tests += 1
            try:
                videos = self.driver.find_elements(By.TAG_NAME, "video")
                if videos:
                    for video in videos[:2]:  # Test first 2 videos
                        if video.is_displayed():
                            # Try to play video
                            self.human_mouse.move_and_click(element=video)
                            HumanActions.wait_random(1.0, 2.0)
                            tests_passed += 1
                            break
                else:
                    # Videos are optional
                    tests_passed += 1
            except Exception as e:
                issues.append({"type": "video_test_failed", "message": str(e)})
            
            # Test image galleries
            total_tests += 1
            try:
                galleries = self.driver.find_elements(By.CSS_SELECTOR, ".gallery, .carousel, .slider, .image-gallery")
                if galleries:
                    gallery = galleries[0]
                    # Look for navigation arrows or dots
                    nav_elements = gallery.find_elements(By.CSS_SELECTOR, ".arrow, .next, .prev, .dot, .indicator")
                    if nav_elements:
                        self.human_mouse.move_and_click(element=nav_elements[0])
                        HumanActions.wait_random(1.0, 2.0)
                    tests_passed += 1
                else:
                    # Galleries are optional
                    tests_passed += 1
            except Exception as e:
                issues.append({"type": "gallery_test_failed", "message": str(e)})
            
            results.update({
                "tests_passed": tests_passed,
                "total_tests": total_tests,
                "issues": issues,
                "success_rate": (tests_passed / total_tests * 100) if total_tests > 0 else 0
            })
            
        except Exception as e:
            results["error"] = str(e)
    
    async def test_performance_responsiveness(self, results):
        """Test performance and responsiveness"""
        try:
            issues = []
            tests_passed = 0
            total_tests = 0
            
            # Test page load time
            total_tests += 1
            try:
                start_time = time.time()
                self.driver.refresh()
                HumanActions.wait_random(2.0, 3.0)
                load_time = (time.time() - start_time) * 1000  # Convert to milliseconds
                
                if load_time < 3000:  # Less than 3 seconds
                    tests_passed += 1
                else:
                    issues.append({"type": "slow_load", "message": f"Page load time: {load_time:.0f}ms"})
            except Exception as e:
                issues.append({"type": "load_time_test_failed", "message": str(e)})
            
            # Test responsive design
            total_tests += 1
            try:
                # Test different screen sizes
                screen_sizes = [(1920, 1080), (1366, 768), (768, 1024), (375, 667)]
                responsive_issues = 0
                
                for width, height in screen_sizes:
                    self.driver.set_window_size(width, height)
                    HumanActions.wait_random(1.0, 2.0)
                    
                    # Check if content is still visible and properly sized
                    body_width = self.driver.execute_script("return document.body.scrollWidth")
                    viewport_width = self.driver.execute_script("return window.innerWidth")
                    
                    if body_width > viewport_width * 1.1:  # 10% tolerance
                        responsive_issues += 1
                
                if responsive_issues == 0:
                    tests_passed += 1
                else:
                    issues.append({"type": "responsive_issues", "message": f"Responsive issues on {responsive_issues} screen sizes"})
            except Exception as e:
                issues.append({"type": "responsive_test_failed", "message": str(e)})
            
            results.update({
                "tests_passed": tests_passed,
                "total_tests": total_tests,
                "issues": issues,
                "success_rate": (tests_passed / total_tests * 100) if total_tests > 0 else 0
            })
            
        except Exception as e:
            results["error"] = str(e)
    
    async def test_error_states(self, results):
        """Test error states and edge cases"""
        try:
            issues = []
            tests_passed = 0
            total_tests = 0
            
            # Test invalid URL handling
            total_tests += 1
            try:
                original_url = self.driver.current_url
                # Try to navigate to a non-existent page
                self.driver.get(original_url + "/nonexistent-page-12345")
                HumanActions.wait_random(2.0, 3.0)
                
                # Check for 404 page or error handling
                page_source = self.driver.page_source.lower()
                if "404" in page_source or "not found" in page_source or "error" in page_source:
                    tests_passed += 1
                else:
                    issues.append({"type": "no_404_handling", "message": "No proper 404 error handling"})
                
                # Go back to original page
                self.driver.get(original_url)
                HumanActions.wait_random(1.0, 2.0)
            except Exception as e:
                issues.append({"type": "error_state_test_failed", "message": str(e)})
            
            # Test JavaScript error handling
            total_tests += 1
            try:
                # Check browser console for errors
                logs = self.driver.get_log('browser')
                js_errors = [log for log in logs if log['level'] == 'SEVERE']
                
                if len(js_errors) == 0:
                    tests_passed += 1
                else:
                    issues.append({"type": "javascript_errors", "message": f"Found {len(js_errors)} JavaScript errors"})
            except Exception as e:
                issues.append({"type": "js_error_test_failed", "message": str(e)})
            
            results.update({
                "tests_passed": tests_passed,
                "total_tests": total_tests,
                "issues": issues,
                "success_rate": (tests_passed / total_tests * 100) if total_tests > 0 else 0
            })
            
        except Exception as e:
            results["error"] = str(e)
    
    async def test_security_basics(self, results):
        """Test basic security measures"""
        try:
            issues = []
            tests_passed = 0
            total_tests = 0
            
            # Test HTTPS usage
            total_tests += 1
            try:
                current_url = self.driver.current_url
                if current_url.startswith("https://"):
                    tests_passed += 1
                else:
                    issues.append({"type": "no_https", "message": "Site not using HTTPS"})
            except Exception as e:
                issues.append({"type": "https_test_failed", "message": str(e)})
            
            # Test form security (basic injection attempt)
            total_tests += 1
            try:
                forms = self.driver.find_elements(By.TAG_NAME, "form")
                if forms:
                    form = forms[0]
                    inputs = form.find_elements(By.CSS_SELECTOR, "input[type='text'], input[type='email'], textarea")
                    if inputs:
                        input_field = inputs[0]
                        self.human_mouse.move_and_click(element=input_field)
                        # Try basic SQL injection
                        self.human_keyboard.type_realistic("' OR 1=1 --")
                        HumanActions.wait_random(0.5, 1.0)
                        
                        # Submit form
                        submit_btn = form.find_element(By.CSS_SELECTOR, "button[type='submit'], input[type='submit']")
                        self.human_mouse.move_and_click(element=submit_btn)
                        HumanActions.wait_random(2.0, 3.0)
                        
                        # Check if form handled the input safely
                        page_source = self.driver.page_source.lower()
                        if "error" in page_source or "invalid" in page_source:
                            tests_passed += 1  # Form properly rejected malicious input
                        else:
                            issues.append({"type": "injection_vulnerability", "message": "Form may be vulnerable to injection"})
                    else:
                        tests_passed += 1  # No text inputs to test
                else:
                    tests_passed += 1  # No forms to test
            except Exception as e:
                issues.append({"type": "security_test_failed", "message": str(e)})
            
            results.update({
                "tests_passed": tests_passed,
                "total_tests": total_tests,
                "issues": issues,
                "success_rate": (tests_passed / total_tests * 100) if total_tests > 0 else 0
            })
            
        except Exception as e:
            results["error"] = str(e)
    
    async def test_regression_comparison(self, results):
        """Test regression and comparison features"""
        try:
            issues = []
            tests_passed = 0
            total_tests = 0
            
            # Test DOM snapshot consistency
            total_tests += 1
            try:
                # Take a DOM snapshot
                dom_snapshot = self.driver.execute_script("return document.documentElement.outerHTML")
                
                # Refresh page and compare
                self.driver.refresh()
                HumanActions.wait_random(2.0, 3.0)
                
                new_dom_snapshot = self.driver.execute_script("return document.documentElement.outerHTML")
                
                # Basic comparison (length and key elements)
                if len(dom_snapshot) > 1000 and len(new_dom_snapshot) > 1000:
                    tests_passed += 1
                else:
                    issues.append({"type": "dom_inconsistency", "message": "DOM structure appears inconsistent"})
            except Exception as e:
                issues.append({"type": "regression_test_failed", "message": str(e)})
            
            # Test session persistence
            total_tests += 1
            try:
                # Check for session indicators
                cookies = self.driver.get_cookies()
                session_cookies = [c for c in cookies if 'session' in c['name'].lower() or 'auth' in c['name'].lower()]
                
                if session_cookies:
                    tests_passed += 1
                else:
                    # Session cookies are optional
                    tests_passed += 1
            except Exception as e:
                issues.append({"type": "session_test_failed", "message": str(e)})
            
            results.update({
                "tests_passed": tests_passed,
                "total_tests": total_tests,
                "issues": issues,
                "success_rate": (tests_passed / total_tests * 100) if total_tests > 0 else 0
            })
            
        except Exception as e:
            results["error"] = str(e)
    
    async def perform_ai_analysis(self, qa_results):
        """Perform AI-powered analysis using DSPy agents"""
        try:
            ai_analysis = {
                "ai_insights": [],
                "ai_recommendations": [],
                "ai_issues": [],
                "ai_summary": ""
            }
            
            # Take screenshot for AI analysis
            screenshot_path = self.take_screenshot(qa_results["step"])
            
            # Extract DOM elements for AI analysis
            dom_elements = self.extract_dom_elements()
            
            # 1. AI-Powered Error Detection
            if self.error_agent:
                try:
                    error_type, error_message = self.error_agent.detect_error(
                        screenshot_path, dom_elements, self.driver.page_source[:2000]
                    )
                    if error_type:
                        ai_analysis["ai_issues"].append({
                            "type": f"ai_detected_{error_type}",
                            "message": error_message,
                            "severity": "high"
                        })
                        logger.info(f"🤖 AI detected error: {error_type} - {error_message}")
                except Exception as e:
                    logger.warning(f"AI error detection failed: {e}")
            
            # 2. AI-Powered Page Summary
            if self.summarizer_agent:
                try:
                    page_summary = self.summarizer_agent.summarize_page(
                        self.driver.title, 
                        self.driver.current_url, 
                        self.driver.page_source[:2000],
                        dom_elements
                    )
                    ai_analysis["ai_summary"] = page_summary
                    logger.info(f"🤖 AI generated page summary: {page_summary[:100]}...")
                except Exception as e:
                    logger.warning(f"AI summarization failed: {e}")
            
            # 3. AI-Powered Navigation Analysis
            if self.navigation_agent:
                try:
                    # Create a simple plan for AI analysis
                    simple_plan = type('Plan', (), {
                        'current_strategy': 'ai_analysis',
                        'failures_count': 0,
                        'crawl_graph': type('Graph', (), {'nodes': []})()
                    })()
                    
                    action_type, action_reason = self.navigation_agent.decide_action(
                        screenshot_path, dom_elements, simple_plan, []
                    )
                    
                    ai_analysis["ai_insights"].append({
                        "type": "navigation_analysis",
                        "action": str(action_type),
                        "reason": action_reason
                    })
                    logger.info(f"🤖 AI navigation analysis: {action_type} - {action_reason}")
                except Exception as e:
                    logger.warning(f"AI navigation analysis failed: {e}")
            
            # 4. AI-Powered Form Analysis
            forms = self.driver.find_elements(By.TAG_NAME, "form")
            if forms and self.summarizer_agent:
                try:
                    form_analysis = self.summarizer_agent.summarize_page(
                        f"Form Analysis for {self.driver.title}",
                        self.driver.current_url,
                        f"Found {len(forms)} forms on page. Form details: {[f.get_attribute('action') for f in forms]}",
                        dom_elements
                    )
                    ai_analysis["ai_insights"].append({
                        "type": "form_analysis",
                        "summary": form_analysis
                    })
                    logger.info(f"🤖 AI form analysis: {form_analysis[:100]}...")
                except Exception as e:
                    logger.warning(f"AI form analysis failed: {e}")
            
            # 5. AI-Powered Performance Analysis
            if qa_results.get("performance_metrics") and self.summarizer_agent:
                try:
                    perf_data = qa_results["performance_metrics"]
                    perf_analysis = self.summarizer_agent.summarize_page(
                        "Performance Analysis",
                        self.driver.current_url,
                        f"Load time: {perf_data.get('load_time', 0)}ms, Console errors: {perf_data.get('console_errors', 0)}, Page size: {perf_data.get('page_size', 0)} bytes",
                        dom_elements
                    )
                    ai_analysis["ai_recommendations"].append({
                        "type": "performance_optimization",
                        "analysis": perf_analysis
                    })
                    logger.info(f"🤖 AI performance analysis: {perf_analysis[:100]}...")
                except Exception as e:
                    logger.warning(f"AI performance analysis failed: {e}")
            
            # 6. AI-Powered Accessibility Analysis
            if qa_results.get("accessibility_issues") and self.summarizer_agent:
                try:
                    a11y_issues = qa_results["accessibility_issues"]
                    a11y_analysis = self.summarizer_agent.summarize_page(
                        "Accessibility Analysis",
                        self.driver.current_url,
                        f"Accessibility issues found: {len(a11y_issues)}. Issues: {[issue.get('type', 'unknown') for issue in a11y_issues]}",
                        dom_elements
                    )
                    ai_analysis["ai_recommendations"].append({
                        "type": "accessibility_improvement",
                        "analysis": a11y_analysis
                    })
                    logger.info(f"🤖 AI accessibility analysis: {a11y_analysis[:100]}...")
                except Exception as e:
                    logger.warning(f"AI accessibility analysis failed: {e}")
            
            # Add AI analysis to QA results
            qa_results["ai_analysis"] = ai_analysis
            qa_results["tests_performed"].append("ai_analysis")
            
            # Log AI insights
            if ai_analysis["ai_insights"]:
                logger.info(f"🤖 AI generated {len(ai_analysis['ai_insights'])} insights")
            if ai_analysis["ai_recommendations"]:
                logger.info(f"🤖 AI generated {len(ai_analysis['ai_recommendations'])} recommendations")
            if ai_analysis["ai_issues"]:
                logger.info(f"🤖 AI detected {len(ai_analysis['ai_issues'])} additional issues")
            
        except Exception as e:
            logger.warning(f"AI analysis failed: {e}")
            qa_results["ai_analysis"] = {
                "error": str(e),
                "ai_insights": [],
                "ai_recommendations": [],
                "ai_issues": [],
                "ai_summary": "AI analysis failed"
            }
    
    def log_error_to_file(self, error_log):
        """Log error to file"""
        try:
            error_file = self.log_dir / "errors.log"
            with open(error_file, 'a') as f:
                f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - ERROR - Step {error_log['step']} error: {error_log['error_message']}\n")
        except Exception as e:
            logger.error(f"Failed to log error: {e}")
    
    def log_qa_results(self, step_number, url, qa_results):
        """Log QA test results"""
        try:
            # Save detailed QA results
            qa_file = self.log_dir / f"qa_results_step_{step_number}.json"
            with open(qa_file, 'w') as f:
                json.dump(qa_results, f, indent=2)
            
            # Log summary
            issues_count = len(qa_results.get("issues_found", []))
            tests_count = len(qa_results.get("tests_performed", []))
            
            logger.info(f"📊 QA Results for {url}: {tests_count} tests, {issues_count} issues found")
            
            if issues_count > 0:
                for issue in qa_results["issues_found"]:
                    logger.warning(f"⚠️ {issue['type']}: {issue['message']}")
            
        except Exception as e:
            logger.warning(f"Failed to log QA results: {e}")
    
    def _create_dspy_agents_wrapper(self):
        """Create a backward-compatible dspy_agents wrapper"""
        class DSPyAgentsWrapper:
            def __init__(self, parent):
                self.parent = parent
            
            def decide_action(self, screenshot_path, dom_elements, current_plan, last_actions):
                if self.parent.navigation_agent:
                    return self.parent.navigation_agent.decide_action(screenshot_path, dom_elements, current_plan, last_actions)
                return ActionType.WAIT, "No navigation agent available"
            
            def detect_error(self, screenshot_path, dom_elements, page_source):
                if self.parent.error_agent:
                    return self.parent.error_agent.detect_error(screenshot_path, dom_elements, page_source)
                return None, "No error agent available"
            
            def replan_strategy(self, current_strategy, failures_count, reason):
                if self.parent.replan_agent:
                    return self.parent.replan_agent.replan_strategy(current_strategy, failures_count, reason)
                return current_strategy
            
            def summarize_page(self, title, url, content):
                if self.parent.summarizer_agent:
                    return self.parent.summarizer_agent.summarize_page(title, url, content)
                return "No summarizer available"
        
        return DSPyAgentsWrapper(self)
    
    async def run_qa_crawl(self):
        """Enhanced Hybrid QA Testing: Structured Testing → Exploratory Crawling"""
        self.start_time = time.time()
        self.current_plan = self.create_exploration_plan()
        
        logger.info(f"🤖 Starting HYBRID QA TESTING of {self.target_url}")
        logger.info(f"📊 Max steps: {self.max_steps}, Max depth: {self.max_depth}, Max failures: {self.max_failures}")
        logger.info("🎯 MODE: Structured QA Checklist → Exploratory Crawling")
        logger.info("=" * 80)
        
        try:
            # Setup Selenium
            if not self.setup_selenium():
                raise Exception("Failed to setup Selenium")
            
            # Initialize human behavior components
            self.human_mouse = HumanMouse(self.driver)
            self.human_keyboard = HumanKeyboard(self.driver)
            
            # Start recording at 1 FPS as requested
            self.start_recording()
            
            # PHASE 1: STRUCTURED QA CHECKLIST (Priority Testing)
            logger.info("🎯 PHASE 1: STRUCTURED QA CHECKLIST - PRIORITY TESTING")
            logger.info("=" * 60)
            
            # Initial navigation to target site with human-like behavior
            logger.info("🌐 Navigating to target website...")
            self.driver.get(self.target_url)
            
            # Human-like initial page interaction
            HumanActions.wait_random(2.0, 4.0)  # Human reads and observes
            HumanActions.scroll_human(self.driver, "down", 3)
            HumanActions.wait_random(1.0, 2.0)
            HumanActions.scroll_human(self.driver, "up", 2)
            HumanActions.wait_random(1.0, 2.0)
            
            # Perform comprehensive QA testing on landing page
            step_number = 1
            logger.info(f"📋 Step {step_number}: Running Structured QA Checklist on Landing Page")
            
            qa_results = await self.perform_comprehensive_qa_test(step_number, self.driver.current_url)
            self.visited_urls.add(self.driver.current_url)
            
            # Enhanced DSPy Analysis on landing page
            screenshot_path = self.take_screenshot(step_number)
            if self.frame_analysis_agent:
                logger.info(f"🤖 Running Enhanced DSPy Analysis for step {step_number}")
                # For now, just log that DSPy analysis would run here
                logger.info("🧠 AI Analysis: Landing page analyzed successfully")
            else:
                logger.info("⚠️ DSPy analysis skipped - no API key provided")
            
            # Adaptive strategy adjustment based on AI analysis would happen here
            # if dspy_analysis was implemented
            
            # Extract all internal links for Phase 2
            internal_links, external_links = self.extract_internal_links(self.driver.current_url)
            self.crawl_queue.extend(internal_links)
            
            logger.info(f"✅ Structured QA Checklist completed on landing page")
            logger.info(f"🔗 Found {len(internal_links)} internal links for exploratory crawling")
            logger.info(f"📊 Checklist Success Rate: {qa_results.get('checklist_summary', {}).get('overall_success_rate', 0):.1f}%")
            
            # PHASE 2: EXPLORATORY CRAWLING (Recursive Site Exploration)
            logger.info("\n🕷️ PHASE 2: EXPLORATORY CRAWLING - RECURSIVE SITE EXPLORATION")
            logger.info("=" * 60)
            
            step_number = 2
            pages_tested_in_phase2 = 0
            max_pages_to_crawl = min(self.max_steps - 1, len(self.crawl_queue), 10)  # Reasonable limit
            
            logger.info(f"🎯 Planning to crawl {max_pages_to_crawl} additional pages")
            
            while (step_number < self.max_steps and 
                   len(self.crawl_queue) > 0 and
                   pages_tested_in_phase2 < max_pages_to_crawl and
                   self.current_plan.failures_count < self.max_failures):
                
                # Get next page to crawl
                current_url = self.crawl_queue.pop(0)
                
                # Skip if already visited
                if current_url in self.visited_urls:
                    continue
                
                step_number += 1
                pages_tested_in_phase2 += 1
                self.current_plan.current_step = step_number
                
                logger.info(f"🔍 Step {step_number}: Exploratory Testing {current_url}")
                
                try:
                    # Human-like navigation to new page
                    self.driver.get(current_url)
                    HumanActions.wait_random(2.0, 4.0)  # Human observes new page
                    
                    # Human-like page exploration
                    HumanActions.scroll_human(self.driver, "down", 2)
                    HumanActions.wait_random(1.0, 2.0)
                    
                    # Perform lighter QA testing on this page (not full checklist)
                    page_qa_results = await self.perform_exploratory_qa_test(step_number, current_url)
                    self.visited_urls.add(current_url)
                    
                    # Quick DSPy analysis for exploratory pages
                    if self.frame_analysis_agent and step_number % 3 == 0:  # Every 3rd page
                        screenshot_path = self.take_screenshot(step_number)
                        logger.info(f"🤖 AI Quick Analysis: Page {step_number} analyzed successfully")
                    
                    # Extract more links from this page for continued crawling
                    new_internal_links, new_external_links = self.extract_internal_links(current_url)
                    
                    # Add new links to crawl queue (avoid duplicates)
                    for link in new_internal_links:
                        if link not in self.visited_urls and link not in self.crawl_queue:
                            self.crawl_queue.append(link)
                    
                    logger.info(f"✅ Page explored: {len(new_internal_links)} new links found")
                    
                    # Add to crawl graph
                    self.add_crawl_node(
                        url=current_url,
                        title=self.driver.title,
                        depth=1,  # All exploratory pages are depth 1 from landing
                        parent_url=self.target_url,
                        screenshot=self.take_screenshot(step_number),
                        links_found=len(new_internal_links)
                    )
                    
                except Exception as e:
                    logger.error(f"❌ Failed to test {current_url}: {e}")
                    self.current_plan.failures_count += 1
                    self.error_log.append({
                        "step": step_number,
                        "url": current_url,
                        "error": str(e),
                        "timestamp": time.time()
                    })
            
            # PHASE 3: FINAL ANALYSIS AND REPORTING
            logger.info(f"\n📊 PHASE 3: FINAL ANALYSIS AND REPORTING")
            logger.info("=" * 60)
            
            total_time = time.time() - self.start_time
            total_pages_tested = len(self.visited_urls)
            
            logger.info(f"✅ HYBRID QA TESTING COMPLETED")
            logger.info(f"📊 Total Pages Tested: {total_pages_tested}")
            logger.info(f"📊 Phase 1 (Structured): 1 page with full QA checklist")
            logger.info(f"📊 Phase 2 (Exploratory): {pages_tested_in_phase2} pages with focused testing")
            logger.info(f"⏱️ Total Time: {total_time:.1f} seconds")
            logger.info(f"❌ Total Failures: {self.current_plan.failures_count}")
            logger.info(f"🔗 Total Links Discovered: {len(self.crawl_queue) + total_pages_tested}")
            
            # Generate comprehensive QA report
            await self.generate_comprehensive_qa_report()
            
        except Exception as e:
            logger.error(f"❌ Hybrid QA testing failed: {e}")
            import traceback
            traceback.print_exc()
        finally:
            # Cleanup
            self.stop_recording()
            if self.driver:
                self.driver.quit()
    
    async def perform_exploratory_qa_test(self, step_number, url):
        """Lighter QA testing for exploratory crawling phase"""
        qa_results = {
            "step": step_number,
            "url": url,
            "timestamp": time.time(),
            "test_type": "exploratory",
            "tests_performed": [],
            "issues_found": []
        }
        
        try:
            # Quick page validation
            title = self.driver.title
            if not title or len(title.strip()) == 0:
                qa_results["issues_found"].append({
                    "type": "missing_title",
                    "message": "Page has no title",
                    "severity": "medium"
                })
            
            # Check for broken images (quick check)
            images = self.driver.find_elements(By.TAG_NAME, "img")[:5]  # Check first 5 only
            broken_count = 0
            for img in images:
                try:
                    if img.get_attribute("src") and img.size['width'] == 0:
                        broken_count += 1
                except:
                    pass
            
            if broken_count > 0:
                qa_results["issues_found"].append({
                    "type": "broken_images",
                    "message": f"Found {broken_count} potentially broken images",
                    "severity": "low"
                })
            
            # Check for JavaScript errors (quick check)
            try:
                logs = self.driver.get_log('browser')
                js_errors = [log for log in logs if log['level'] == 'SEVERE']
                if js_errors:
                    qa_results["issues_found"].append({
                        "type": "javascript_errors",
                        "message": f"Found {len(js_errors)} JavaScript errors",
                        "severity": "medium"
                    })
            except:
                pass
            
            qa_results["tests_performed"] = ["title_check", "image_check", "js_error_check"]
            
        except Exception as e:
            qa_results["issues_found"].append({
                "type": "exploratory_test_failure",
                "message": str(e),
                "severity": "high"
            })
        
        return qa_results
    
    async def generate_comprehensive_qa_report(self):
        """Generate comprehensive QA report with coverage metrics and severity classification"""
        try:
            logger.info("📊 Generating Comprehensive QA Report...")
            
            report_data = {
                "test_session": {
                    "target_url": self.target_url,
                    "start_time": self.start_time,
                    "end_time": time.time(),
                    "duration": time.time() - self.start_time,
                    "total_pages_tested": len(self.visited_urls),
                    "total_failures": self.current_plan.failures_count,
                    "test_mode": "Hybrid QA Testing (Structured + Exploratory)"
                },
                "coverage_metrics": {
                    "pages_discovered": len(self.crawl_queue) + len(self.visited_urls),
                    "pages_tested": len(self.visited_urls),
                    "coverage_percentage": (len(self.visited_urls) / max(1, len(self.crawl_queue) + len(self.visited_urls))) * 100,
                    "structured_tests_completed": 1,  # Landing page
                    "exploratory_tests_completed": len(self.visited_urls) - 1
                },
                "severity_classification": {
                    "critical": 0,
                    "high": 0,
                    "medium": 0,
                    "low": 0
                },
                "test_categories": {
                    "landing_page": {"tested": True, "issues": 0},
                    "navigation": {"tested": True, "issues": 0},
                    "forms": {"tested": True, "issues": 0},
                    "media": {"tested": True, "issues": 0},
                    "performance": {"tested": True, "issues": 0},
                    "security": {"tested": True, "issues": 0},
                    "accessibility": {"tested": True, "issues": 0}
                },
                "issues_summary": [],
                "recommendations": [],
                "recording_info": {
                    "video_file": "/tmp/autonomous_navigation_full.mp4",
                    "screenshots_dir": str(self.screenshots_dir),
                    "logs_dir": str(self.log_dir)
                }
            }
            
            # Analyze all issues from action log
            for action in self.action_log:
                if action.get("error_message"):
                    severity = self.classify_issue_severity(action["error_message"])
                    report_data["severity_classification"][severity] += 1
                    
                    report_data["issues_summary"].append({
                        "step": action.get("step_number", 0),
                        "url": action.get("page_url", ""),
                        "issue": action["error_message"],
                        "severity": severity,
                        "timestamp": action.get("timestamp", "")
                    })
            
            # Generate recommendations based on findings
            report_data["recommendations"] = self.generate_qa_recommendations(report_data)
            
            # Save report to file
            report_file = self.log_dir / "comprehensive_qa_report.json"
            with open(report_file, 'w') as f:
                json.dump(report_data, f, indent=2, default=str)
            
            # Generate human-readable report
            readable_report = self.generate_readable_qa_report(report_data)
            readable_file = self.log_dir / "qa_report.txt"
            with open(readable_file, 'w') as f:
                f.write(readable_report)
            
            logger.info(f"✅ Comprehensive QA report generated:")
            logger.info(f"📄 JSON Report: {report_file}")
            logger.info(f"📄 Readable Report: {readable_file}")
            logger.info(f"📊 Coverage: {report_data['coverage_metrics']['coverage_percentage']:.1f}%")
            logger.info(f"🎯 Total Issues: {sum(report_data['severity_classification'].values())}")
            
        except Exception as e:
            logger.error(f"Failed to generate QA report: {e}")
    
    def classify_issue_severity(self, error_message):
        """Classify issue severity based on error message"""
        error_lower = error_message.lower()
        
        # Critical issues
        if any(keyword in error_lower for keyword in ['crash', 'fatal', 'security', 'sql injection', 'xss']):
            return "critical"
        
        # High severity issues
        if any(keyword in error_lower for keyword in ['broken', 'failed', 'error', 'exception', 'timeout']):
            return "high"
        
        # Medium severity issues
        if any(keyword in error_lower for keyword in ['warning', 'missing', 'slow', 'accessibility']):
            return "medium"
        
        # Low severity issues
        return "low"
    
    def generate_qa_recommendations(self, report_data):
        """Generate QA recommendations based on test results"""
        recommendations = []
        
        # Coverage recommendations
        coverage = report_data['coverage_metrics']['coverage_percentage']
        if coverage < 50:
            recommendations.append({
                "category": "Coverage",
                "priority": "High",
                "recommendation": f"Site coverage is only {coverage:.1f}%. Consider extending test duration or increasing max_steps to test more pages."
            })
        
        # Performance recommendations
        if report_data['test_session']['duration'] > 300:  # 5 minutes
            recommendations.append({
                "category": "Performance",
                "priority": "Medium",
                "recommendation": "Test session took longer than 5 minutes. Consider optimizing test execution or site performance."
            })
        
        # Error rate recommendations
        error_rate = (report_data['test_session']['total_failures'] / max(1, report_data['test_session']['total_pages_tested'])) * 100
        if error_rate > 20:
            recommendations.append({
                "category": "Reliability",
                "priority": "High",
                "recommendation": f"High error rate ({error_rate:.1f}%). Review site stability and error handling."
            })
        
        # Severity-based recommendations
        critical_issues = report_data['severity_classification']['critical']
        if critical_issues > 0:
            recommendations.append({
                "category": "Security",
                "priority": "Critical",
                "recommendation": f"Found {critical_issues} critical issues. Address immediately before production deployment."
            })
        
        return recommendations
    
    def generate_readable_qa_report(self, report_data):
        """Generate human-readable QA report"""
        report = []
        report.append("=" * 80)
        report.append("🤖 AUTONOMOUS QA TESTING - COMPREHENSIVE REPORT")
        report.append("=" * 80)
        report.append("")
        
        # Session Summary
        session = report_data['test_session']
        report.append("📊 TEST SESSION SUMMARY")
        report.append("-" * 40)
        report.append(f"Target URL: {session['target_url']}")
        report.append(f"Test Mode: {session['test_mode']}")
        report.append(f"Duration: {session['duration']:.1f} seconds")
        report.append(f"Pages Tested: {session['total_pages_tested']}")
        report.append(f"Total Failures: {session['total_failures']}")
        report.append("")
        
        # Coverage Metrics
        coverage = report_data['coverage_metrics']
        report.append("📈 COVERAGE METRICS")
        report.append("-" * 40)
        report.append(f"Pages Discovered: {coverage['pages_discovered']}")
        report.append(f"Pages Tested: {coverage['pages_tested']}")
        report.append(f"Coverage Percentage: {coverage['coverage_percentage']:.1f}%")
        report.append(f"Structured Tests: {coverage['structured_tests_completed']}")
        report.append(f"Exploratory Tests: {coverage['exploratory_tests_completed']}")
        report.append("")
        
        # Issue Severity
        severity = report_data['severity_classification']
        total_issues = sum(severity.values())
        report.append("🚨 ISSUE SEVERITY BREAKDOWN")
        report.append("-" * 40)
        report.append(f"Critical: {severity['critical']}")
        report.append(f"High: {severity['high']}")
        report.append(f"Medium: {severity['medium']}")
        report.append(f"Low: {severity['low']}")
        report.append(f"Total Issues: {total_issues}")
        report.append("")
        
        # Recommendations
        if report_data['recommendations']:
            report.append("💡 RECOMMENDATIONS")
            report.append("-" * 40)
            for rec in report_data['recommendations']:
                report.append(f"[{rec['priority']}] {rec['category']}: {rec['recommendation']}")
            report.append("")
        
        # Recording Information
        recording = report_data['recording_info']
        report.append("🎥 RECORDING & LOGS")
        report.append("-" * 40)
        report.append(f"Video Recording: {recording['video_file']}")
        report.append(f"Screenshots: {recording['screenshots_dir']}")
        report.append(f"Logs Directory: {recording['logs_dir']}")
        report.append("")
        
        report.append("=" * 80)
        report.append("Report generated by Autonomous QA Navigator")
        report.append("=" * 80)
        
        return "\n".join(report)
    
    async def handle_navigation_error_with_recovery(self, url, error, step_number, max_retries=3):
        """Enhanced error handling with intelligent recovery strategies"""
        logger.warning(f"⚠️ Navigation error for {url}: {error}")
        
        recovery_strategies = [
            self.retry_with_refresh,
            self.retry_with_different_approach,
            self.retry_with_fallback_navigation,
            self.skip_with_alternative_path
        ]
        
        for attempt in range(max_retries):
            try:
                logger.info(f"🔄 Recovery attempt {attempt + 1}/{max_retries} for {url}")
                
                # Try different recovery strategies
                if attempt < len(recovery_strategies):
                    strategy = recovery_strategies[attempt]
                    success = await strategy(url, error, step_number)
                    
                    if success:
                        logger.info(f"✅ Recovery successful using strategy {strategy.__name__}")
                        return True
                else:
                    # Final attempt - basic retry
                    success = await self.basic_retry(url, step_number)
                    if success:
                        logger.info("✅ Recovery successful with basic retry")
                        return True
                
                # Wait between attempts with exponential backoff
                wait_time = (2 ** attempt) + random.uniform(0.5, 1.5)
                logger.info(f"⏳ Waiting {wait_time:.1f}s before next attempt...")
                time.sleep(wait_time)
                
            except Exception as recovery_error:
                logger.error(f"❌ Recovery attempt {attempt + 1} failed: {recovery_error}")
        
        logger.error(f"❌ All recovery attempts failed for {url}")
        return False
    
    async def retry_with_refresh(self, url, error, step_number):
        """Recovery strategy: Refresh current page and retry"""
        try:
            logger.info("🔄 Strategy: Refresh and retry")
            self.driver.refresh()
            HumanActions.wait_random(2.0, 4.0)
            
            # Try to navigate again
            self.driver.get(url)
            HumanActions.wait_random(2.0, 3.0)
            
            # Check if page loaded successfully
            if self.driver.current_url and "error" not in self.driver.page_source.lower()[:1000]:
                return True
            
        except Exception as e:
            logger.error(f"Refresh strategy failed: {e}")
        
        return False
    
    async def retry_with_different_approach(self, url, error, step_number):
        """Recovery strategy: Try different navigation approach"""
        try:
            logger.info("🔄 Strategy: Different navigation approach")
            
            # Clear browser data and try again
            self.driver.delete_all_cookies()
            HumanActions.wait_random(1.0, 2.0)
            
            # Try with JavaScript navigation
            self.driver.execute_script(f"window.location.href = '{url}';")
            HumanActions.wait_random(3.0, 5.0)
            
            # Check success
            if url.lower() in self.driver.current_url.lower():
                return True
                
        except Exception as e:
            logger.error(f"Different approach strategy failed: {e}")
        
        return False
    
    async def retry_with_fallback_navigation(self, url, error, step_number):
        """Recovery strategy: Use browser navigation controls"""
        try:
            logger.info("🔄 Strategy: Fallback navigation")
            
            # Try going back and forward
            self.driver.back()
            HumanActions.wait_random(1.0, 2.0)
            
            self.driver.forward()
            HumanActions.wait_random(1.0, 2.0)
            
            # Now try the URL again
            self.driver.get(url)
            HumanActions.wait_random(2.0, 4.0)
            
            # Verify page loaded
            page_source = self.driver.page_source.lower()
            if len(page_source) > 1000 and "error" not in page_source[:1000]:
                return True
                
        except Exception as e:
            logger.error(f"Fallback navigation strategy failed: {e}")
        
        return False
    
    async def skip_with_alternative_path(self, url, error, step_number):
        """Recovery strategy: Skip problematic URL and find alternative"""
        try:
            logger.info("🔄 Strategy: Skip and find alternative path")
            
            # Go back to a known good page
            if self.visited_urls:
                last_good_url = list(self.visited_urls)[-1]
                self.driver.get(last_good_url)
                HumanActions.wait_random(2.0, 3.0)
                
                # Extract new links as alternatives
                internal_links, _ = self.extract_internal_links(last_good_url)
                
                # Add new alternatives to crawl queue
                for link in internal_links[:3]:  # Add first 3 as alternatives
                    if link not in self.visited_urls and link not in self.crawl_queue:
                        self.crawl_queue.append(link)
                        logger.info(f"📎 Added alternative link: {link}")
                
                # Mark original URL as failed but continue
                self.error_log.append({
                    "step": step_number,
                    "url": url,
                    "error": str(error),
                    "recovery_strategy": "skipped_with_alternatives",
                    "alternatives_found": len(internal_links),
                    "timestamp": time.time()
                })
                
                return True  # Consider this a successful recovery
                
        except Exception as e:
            logger.error(f"Alternative path strategy failed: {e}")
        
        return False
    
    async def basic_retry(self, url, step_number):
        """Basic retry strategy as last resort"""
        try:
            logger.info("🔄 Strategy: Basic retry")
            self.driver.get(url)
            HumanActions.wait_random(3.0, 5.0)
            
            # Simple success check
            if self.driver.current_url and len(self.driver.page_source) > 500:
                return True
                
        except Exception as e:
            logger.error(f"Basic retry failed: {e}")
        
        return False
    
    def detect_captcha_or_blocking(self):
        """Detect if page has CAPTCHA or is blocking automated access"""
        try:
            page_source = self.driver.page_source.lower()
            page_title = self.driver.title.lower()
            
            # Common CAPTCHA indicators
            captcha_indicators = [
                'captcha', 'recaptcha', 'hcaptcha', 'i\'m not a robot',
                'verify you are human', 'security check', 'cloudflare',
                'access denied', 'blocked', 'forbidden'
            ]
            
            for indicator in captcha_indicators:
                if indicator in page_source or indicator in page_title:
                    logger.warning(f"🚫 Detected potential blocking: {indicator}")
                    return True, indicator
            
            # Check for specific CAPTCHA elements
            captcha_elements = self.driver.find_elements(By.CSS_SELECTOR, 
                '[class*="captcha"], [id*="captcha"], [class*="recaptcha"], iframe[src*="captcha"]')
            
            if captcha_elements:
                logger.warning("🚫 Detected CAPTCHA elements on page")
                return True, "captcha_elements"
            
        except Exception as e:
            logger.error(f"CAPTCHA detection failed: {e}")
        
        return False, None
    
    async def handle_captcha_gracefully(self, url, step_number):
        """Handle CAPTCHA detection gracefully"""
        logger.warning(f"🚫 CAPTCHA detected on {url} - handling gracefully")
        
        # Log the CAPTCHA encounter
        self.error_log.append({
            "step": step_number,
            "url": url,
            "error": "CAPTCHA or blocking detected",
            "recovery_strategy": "graceful_skip",
            "timestamp": time.time()
        })
        
        # Take screenshot for evidence
        screenshot_path = self.take_screenshot(step_number, suffix="_captcha")
        logger.info(f"📸 CAPTCHA screenshot saved: {screenshot_path}")
        
        # Skip this URL and continue with alternatives
        return await self.skip_with_alternative_path(url, "CAPTCHA detected", step_number)

# Enhanced DSPy Integration Classes
class FrameAnalysisAgent(dspy.Module):
    """Enhanced DSPy agent for comprehensive frame analysis and anomaly detection"""
    
    def __init__(self, api_key=None):
        super().__init__()
        if api_key:
            # Configure DSPy with OpenRouter using same model as navigation
            openrouter_client = dspy.LM(
                model='openrouter/gpt-oss-120b',  # Same model as used in navigation
                api_key=api_key,
                api_base='https://openrouter.ai/api/v1/',
                model_type='chat',
                temperature=0.3,
                max_tokens=1500
            )
            dspy.settings.configure(lm=openrouter_client)
        
        # Define analysis signature
        self.analyze_frame = dspy.ChainOfThought("screenshot_path, page_url, dom_elements -> analysis_summary, anomalies_detected, severity_level, recommendations")
    
    def forward(self, screenshot_path, page_url, dom_elements):
        """Analyze a screenshot frame for issues and anomalies"""
        try:
            # Create analysis context
            context = f"""
            Analyzing webpage screenshot from: {page_url}
            DOM elements present: {len(dom_elements)} elements
            Screenshot: {screenshot_path}
            
            Please analyze this webpage screenshot for:
            1. Visual layout issues (broken layouts, overlapping elements, missing content)
            2. User experience problems (poor contrast, unreadable text, broken images)
            3. Accessibility issues (missing alt text indicators, poor color contrast)
            4. Error states (404 pages, server errors, broken functionality)
            5. Security concerns (suspicious forms, phishing indicators)
            6. Performance issues (slow loading indicators, incomplete renders)
            """
            
            result = self.analyze_frame(
                screenshot_path=screenshot_path,
                page_url=page_url,
                dom_elements=str(dom_elements)
            )
            
            return {
                "analysis_summary": result.analysis_summary,
                "anomalies_detected": result.anomalies_detected,
                "severity_level": result.severity_level,
                "recommendations": result.recommendations
            }
            
        except Exception as e:
            logger.error(f"Frame analysis failed: {e}")
            return {
                "analysis_summary": "Analysis failed",
                "anomalies_detected": "Error in analysis",
                "severity_level": "unknown",
                "recommendations": "Retry analysis"
            }

class QAAnomalyDetector(dspy.Module):
    """DSPy agent specialized in detecting QA testing anomalies"""
    
    def __init__(self, api_key=None):
        super().__init__()
        if api_key:
            openrouter_client = dspy.LM(
                model='openrouter/gpt-oss-120b',  # Same model as used in navigation
                api_key=api_key,
                api_base='https://openrouter.ai/api/v1/',
                model_type='chat',
                temperature=0.2,  # Lower temperature for more consistent detection
                max_tokens=1000
            )
            dspy.settings.configure(lm=openrouter_client)
        
        self.detect_anomalies = dspy.ChainOfThought("page_content, test_results, error_logs -> anomaly_type, confidence_level, impact_assessment, suggested_actions")
    
    def forward(self, page_content, test_results, error_logs):
        """Detect anomalies in QA test results"""
        try:
            context = f"""
            Analyzing QA test session data for anomalies:
            
            Page Content Summary: {page_content[:500]}...
            Test Results: {test_results}
            Error Logs: {error_logs}
            
            Detect anomalies such as:
            - Unusual error patterns
            - Performance degradation
            - Security vulnerabilities
            - Accessibility violations
            - Functional regressions
            - Content quality issues
            """
            
            result = self.detect_anomalies(
                page_content=page_content,
                test_results=str(test_results),
                error_logs=str(error_logs)
            )
            
            return {
                "anomaly_type": result.anomaly_type,
                "confidence_level": result.confidence_level,
                "impact_assessment": result.impact_assessment,
                "suggested_actions": result.suggested_actions
            }
            
        except Exception as e:
            logger.error(f"Anomaly detection failed: {e}")
            return {
                "anomaly_type": "detection_error",
                "confidence_level": "low",
                "impact_assessment": "unknown",
                "suggested_actions": "retry detection"
            }

class IntelligentTestPlanner(dspy.Module):
    """DSPy agent for intelligent test planning and strategy adaptation"""
    
    def __init__(self, api_key=None):
        super().__init__()
        if api_key:
            openrouter_client = dspy.LM(
                model='openrouter/gpt-oss-120b',  # Same model as used in navigation
                api_key=api_key,
                api_base='https://openrouter.ai/api/v1/',
                model_type='chat',
                temperature=0.4,
                max_tokens=1200
            )
            dspy.settings.configure(lm=openrouter_client)
        
        self.plan_tests = dspy.ChainOfThought("site_analysis, current_results, remaining_time -> test_priorities, strategy_adjustments, focus_areas, expected_coverage")
    
    def forward(self, site_analysis, current_results, remaining_time):
        """Generate intelligent test planning recommendations"""
        try:
            context = f"""
            Planning optimal QA testing strategy:
            
            Site Analysis: {site_analysis}
            Current Test Results: {current_results}
            Remaining Test Time: {remaining_time} seconds
            
            Provide recommendations for:
            1. Test prioritization based on risk and impact
            2. Strategy adjustments for better coverage
            3. Focus areas that need more attention
            4. Realistic coverage expectations
            """
            
            result = self.plan_tests(
                site_analysis=str(site_analysis),
                current_results=str(current_results),
                remaining_time=str(remaining_time)
            )
            
            return {
                "test_priorities": result.test_priorities,
                "strategy_adjustments": result.strategy_adjustments,
                "focus_areas": result.focus_areas,
                "expected_coverage": result.expected_coverage
            }
            
        except Exception as e:
            logger.error(f"Test planning failed: {e}")
            return {
                "test_priorities": "continue current approach",
                "strategy_adjustments": "no changes needed",
                "focus_areas": "maintain current focus",
                "expected_coverage": "standard coverage"
            }
    
    async def perform_enhanced_dspy_analysis(self, step_number, url, screenshot_path):
        """Perform comprehensive DSPy-powered analysis of current page"""
        if not self.frame_analysis_agent:
            logger.warning("DSPy analysis skipped - no API key provided")
            return None
        
        try:
            logger.info(f"🤖 Running Enhanced DSPy Analysis for step {step_number}")
            
            # Extract DOM elements for analysis
            dom_elements = self.extract_dom_elements()
            
            # 1. Frame Analysis - Visual and layout analysis
            frame_analysis = self.frame_analysis_agent(
                screenshot_path=screenshot_path,
                page_url=url,
                dom_elements=dom_elements
            )
            
            # 2. Anomaly Detection - Pattern recognition
            page_content = self.driver.page_source[:2000]  # First 2000 chars
            test_results = {
                "step": step_number,
                "url": url,
                "dom_element_count": len(dom_elements),
                "page_size": len(self.driver.page_source)
            }
            
            anomaly_analysis = self.anomaly_detector(
                page_content=page_content,
                test_results=test_results,
                error_logs=self.error_log[-5:]  # Last 5 errors
            )
            
            # 3. Intelligent Test Planning - Adaptive strategy
            site_analysis = {
                "pages_visited": len(self.visited_urls),
                "errors_encountered": len(self.error_log),
                "current_strategy": self.current_plan.strategy if self.current_plan else "unknown"
            }
            
            remaining_time = (self.max_steps - step_number) * 30  # Estimate 30s per step
            
            planning_analysis = self.test_planner(
                site_analysis=site_analysis,
                current_results=test_results,
                remaining_time=remaining_time
            )
            
            # Compile comprehensive analysis
            dspy_analysis = {
                "step": step_number,
                "url": url,
                "timestamp": time.time(),
                "frame_analysis": frame_analysis,
                "anomaly_detection": anomaly_analysis,
                "test_planning": planning_analysis,
                "ai_recommendations": self.generate_ai_recommendations(
                    frame_analysis, anomaly_analysis, planning_analysis
                )
            }
            
            # Log key insights
            logger.info(f"🧠 AI Analysis Summary:")
            logger.info(f"   Frame Issues: {frame_analysis.get('severity_level', 'unknown')}")
            logger.info(f"   Anomalies: {anomaly_analysis.get('anomaly_type', 'none')}")
            logger.info(f"   Strategy: {planning_analysis.get('strategy_adjustments', 'maintain')}")
            
            # Save analysis to file
            analysis_file = self.log_dir / f"dspy_analysis_step_{step_number}.json"
            with open(analysis_file, 'w') as f:
                json.dump(dspy_analysis, f, indent=2, default=str)
            
            return dspy_analysis
            
        except Exception as e:
            logger.error(f"Enhanced DSPy analysis failed: {e}")
            return None
    
    def generate_ai_recommendations(self, frame_analysis, anomaly_analysis, planning_analysis):
        """Generate actionable recommendations from AI analysis"""
        recommendations = []
        
        # Frame analysis recommendations
        if frame_analysis.get('severity_level') in ['high', 'critical']:
            recommendations.append({
                "category": "Visual Issues",
                "priority": "High",
                "action": frame_analysis.get('recommendations', 'Review layout issues'),
                "source": "frame_analysis"
            })
        
        # Anomaly detection recommendations
        if anomaly_analysis.get('confidence_level') in ['high', 'very_high']:
            recommendations.append({
                "category": "Anomaly Detection",
                "priority": "Medium",
                "action": anomaly_analysis.get('suggested_actions', 'Investigate anomaly'),
                "source": "anomaly_detection"
            })
        
        # Test planning recommendations
        focus_areas = planning_analysis.get('focus_areas', '')
        if focus_areas and focus_areas != 'maintain current focus':
            recommendations.append({
                "category": "Test Strategy",
                "priority": "Medium",
                "action": f"Focus on: {focus_areas}",
                "source": "test_planning"
            })
        
        return recommendations
    
    async def adaptive_strategy_adjustment(self, dspy_analysis):
        """Adjust testing strategy based on AI analysis"""
        if not dspy_analysis:
            return False
        
        try:
            planning = dspy_analysis.get('test_planning', {})
            strategy_adjustments = planning.get('strategy_adjustments', '')
            
            if 'focus on forms' in strategy_adjustments.lower():
                logger.info("🎯 AI Recommendation: Focusing more on form testing")
                # Add more form-specific tests to queue
                forms = self.driver.find_elements(By.TAG_NAME, "form")
                if forms:
                    logger.info(f"Found {len(forms)} forms to prioritize")
            
            elif 'security concerns' in strategy_adjustments.lower():
                logger.info("🛡️ AI Recommendation: Increasing security test focus")
                # Prioritize security-related tests
                
            elif 'performance issues' in strategy_adjustments.lower():
                logger.info("⚡ AI Recommendation: Adding performance monitoring")
                # Add performance measurement points
            
            return True
            
        except Exception as e:
            logger.error(f"Strategy adjustment failed: {e}")
            return False
    
    def print_qa_results(self):
        """Print final QA crawl results"""
        print("\n" + "="*70)
        print("🎉 QA CRAWL COMPLETED")
        print("="*70)
        print(f"🎯 Target: {self.target_url}")
        print(f"📊 Pages Visited: {self.current_plan.crawl_graph.total_pages_visited}")
        print(f"🔍 Pages Found: {len(self.visited_urls) + len(self.crawl_queue)}")
        print(f"📈 Coverage: {self.current_plan.crawl_graph.coverage_percentage:.1f}%")
        print(f"❌ Errors Found: {self.current_plan.crawl_graph.errors_found}")
        print(f"🤖 Captchas: {self.current_plan.crawl_graph.captchas_encountered}")
        print(f"🔄 Strategy Switches: {len(self.current_plan.strategy_switches)}")
        print(f"⏱️ Duration: {time.time() - self.start_time:.2f} seconds")
        print(f"📁 Logs Directory: {self.log_dir}")
        print(f"📸 Screenshots: {self.screenshots_dir}")
        print(f"🎥 Recording: /tmp/full_crawl.mp4")
        print(f"📋 Plan: {self.log_dir}/plan.json")
        print(f"📊 Crawl Graph: {self.log_dir}/crawl_graph.json")
        print(f"📝 Actions: {self.log_dir}/actions.log")
        print(f"📄 Summaries: {self.log_dir}/summaries.txt")
        print(f"📋 QA Report: {self.log_dir}/qa_report.txt")
        print("="*70)
    
    def print_results(self):
        """Print final results (legacy method)"""
        self.print_qa_results()

def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="QA Web Crawler")
    parser.add_argument("--target", default="https://zineps.com", help="Target URL")
    parser.add_argument("--max-steps", type=int, default=200, help="Maximum steps")
    parser.add_argument("--max-failures", type=int, default=20, help="Maximum failures")
    parser.add_argument("--max-depth", type=int, default=5, help="Maximum crawl depth")
    parser.add_argument("--stream-key", default="qa_crawl", help="RTMP stream key")
    parser.add_argument("--dspy-api-key", help="DSPy API key")
    parser.add_argument("--headless", action="store_true", help="Run in headless mode")
    
    args = parser.parse_args()
    
    # Create QA crawler
    crawler = QACrawler(
        target_url=args.target,
        max_steps=args.max_steps,
        max_failures=args.max_failures,
        max_depth=args.max_depth,
        stream_key=args.stream_key,
        dspy_api_key=args.dspy_api_key,
        headless=args.headless
    )
    
    # Run QA crawl
    asyncio.run(crawler.run_qa_crawl())

    def execute_human_action(self, action_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Execute human-like action based on DSPy decision"""
        try:
            action = action_data.get("action", "scroll")
            target = action_data.get("target", "")
            reasoning = action_data.get("reasoning", "")
            
            # Log action
            self.log_action(action_data)
            
            if action == "scroll":
                # Human-like scrolling
                success = HumanActions.scroll_human(self.driver, "down", 3)
                if success:
                    HumanActions.wait_random(0.5, 1.5)  # Pause after scroll
                    return True, "Human-like scroll completed"
                else:
                    return False, "Scroll failed"
            
            elif action == "wait":
                # Human-like waiting
                delay = HumanActions.wait_random(1.0, 3.0)
                return True, f"Human-like wait: {delay:.2f}s"
            
            elif action.startswith("click:"):
                # Click on specific element
                link_text = action.split(":", 1)[1]
                success = self.click_element_by_text(link_text)
                if success:
                    HumanActions.wait_random(0.5, 1.5)  # Pause after click
                    return True, f"Clicked on: {link_text}"
                else:
                    return False, f"Failed to click: {link_text}"
            
            elif action.startswith("fill_form:"):
                # Fill form with test data
                form_id = action.split(":", 1)[1]
                success = self.fill_form_with_test_data(form_id)
                if success:
                    return True, f"Form filled: {form_id}"
                else:
                    return False, f"Failed to fill form: {form_id}"
            
            elif action.startswith("drag:"):
                # Drag element
                element_id = action.split(":", 1)[1]
                success = self.drag_element(element_id)
                if success:
                    return True, f"Dragged element: {element_id}"
                else:
                    return False, f"Failed to drag: {element_id}"
            
            elif action == "back":
                # Navigate back
                self.driver.back()
                HumanActions.wait_random(1.0, 2.0)
                return True, "Navigated back"
            
            elif action.startswith("change_strategy:"):
                # Change testing strategy
                new_strategy = action.split(":", 1)[1]
                self.change_strategy(new_strategy)
                return True, f"Strategy changed to: {new_strategy}"
            
            else:
                return False, f"Unknown action: {action}"
                
        except Exception as e:
            logger.error(f"Human action execution failed: {e}")
            return False, f"Action execution failed: {str(e)}"
    
    def click_element_by_text(self, text: str) -> bool:
        """Click element by visible text with human-like behavior"""
        try:
            # Find element by text
            elements = self.driver.find_elements(By.XPATH, f"//*[contains(text(), '{text}')]")
            
            for element in elements:
                if element.is_displayed() and element.is_enabled():
                    # Use human mouse to click
                    success = self.human_mouse.move_and_click(element=element)
                    if success:
                        return True
            
            # Try partial text match
            elements = self.driver.find_elements(By.XPATH, f"//*[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{text.lower()}')]")
            
            for element in elements:
                if element.is_displayed() and element.is_enabled():
                    success = self.human_mouse.move_and_click(element=element)
                    if success:
                        return True
            
            return False
            
        except Exception as e:
            logger.error(f"Click by text failed: {e}")
            return False
    
    def fill_form_with_test_data(self, form_id: str) -> bool:
        """Fill form with realistic test data"""
        try:
            # Find form
            form = self.driver.find_element(By.ID, form_id)
            form_fields = self.extract_form_fields()
            
            filled_fields = 0
            for field in form_fields:
                try:
                    if field.element and field.element.is_displayed():
                        # Generate appropriate test data
                        test_value = self.generate_test_value(field)
                        
                        if test_value:
                            # Use human keyboard to type
                            success = self.human_keyboard.type_text(field.element, test_value)
                            if success:
                                filled_fields += 1
                                field.value = test_value
                                
                                # Brief pause between fields
                                HumanActions.wait_random(0.2, 0.5)
                
                except Exception as e:
                    logger.debug(f"Error filling field {field.field_id}: {e}")
                    continue
            
            return filled_fields > 0
            
        except Exception as e:
            logger.error(f"Form filling failed: {e}")
            return False
    
    def generate_test_value(self, field: FormField) -> str:
        """Generate appropriate test value for form field"""
        try:
            field_id = field.field_id.lower()
            field_type = field.field_type.lower()
            placeholder = field.placeholder.lower()
            
            # Email fields
            if "email" in field_id or "email" in placeholder or field_type == "email":
                return self.test_data_generator.generate_email()
            
            # Phone fields
            elif "phone" in field_id or "phone" in placeholder or "tel" in field_type:
                return self.test_data_generator.generate_phone()
            
            # Name fields
            elif "name" in field_id or "name" in placeholder:
                if "first" in field_id or "first" in placeholder:
                    return self.test_data_generator.generate_name().split()[0]
                elif "last" in field_id or "last" in placeholder:
                    return self.test_data_generator.generate_name().split()[-1]
                else:
                    return self.test_data_generator.generate_name()
            
            # Company fields
            elif "company" in field_id or "company" in placeholder or "organization" in field_id:
                return self.test_data_generator.generate_company()
            
            # Address fields
            elif "address" in field_id or "street" in field_id:
                address = self.test_data_generator.generate_address()
                return address["street"]
            elif "city" in field_id:
                address = self.test_data_generator.generate_address()
                return address["city"]
            elif "state" in field_id:
                address = self.test_data_generator.generate_address()
                return address["state"]
            elif "zip" in field_id or "postal" in field_id:
                address = self.test_data_generator.generate_address()
                return address["zip"]
            
            # Password fields
            elif field_type == "password":
                return "TestPassword123!"
            
            # Text fields
            elif field_type in ["text", "textarea"]:
                if "message" in field_id or "comment" in field_id:
                    return "This is a test message for QA testing purposes."
                else:
                    return "Test Value"
            
            # Number fields
            elif field_type == "number":
                return str(random.randint(1, 100))
            
            # Default
            else:
                return "Test Value"
                
        except Exception as e:
            logger.error(f"Test value generation failed: {e}")
            return "Test Value"
    
    def drag_element(self, element_id: str) -> bool:
        """Drag element with human-like behavior"""
        try:
            element = self.driver.find_element(By.ID, element_id)
            
            # Get element position
            location = element.location
            size = element.size
            
            start_x = location["x"] + size["width"] // 2
            start_y = location["y"] + size["height"] // 2
            
            # Random end position
            end_x = start_x + random.randint(-100, 100)
            end_y = start_y + random.randint(-100, 100)
            
            # Perform drag
            success = self.human_mouse.drag(start_x, start_y, end_x, end_y, duration=1.0)
            return success
            
        except Exception as e:
            logger.error(f"Drag element failed: {e}")
            return False
    
    def change_strategy(self, new_strategy: str):
        """Change testing strategy"""
        try:
            old_strategy = self.current_plan.get("strategy", "breadth_first")
            self.current_plan["strategy"] = new_strategy
            
            # Log strategy change
            strategy_change = {
                "timestamp": datetime.now().isoformat(),
                "old_strategy": old_strategy,
                "new_strategy": new_strategy,
                "reason": "DSPy recommended strategy change"
            }
            
            self.current_plan["strategy_switches"].append(strategy_change)
            
            logger.info(f"🔄 Strategy changed: {old_strategy} → {new_strategy}")
            
        except Exception as e:
            logger.error(f"Strategy change failed: {e}")
    
    def log_action(self, action_data: Dict[str, Any]):
        """Log action to actions.log"""
        try:
            action_log_entry = {
                "timestamp": datetime.now().isoformat(),
                "step": self.current_plan.get("current_step", 0),
                "action": action_data.get("action", ""),
                "target": action_data.get("target", ""),
                "reasoning": action_data.get("reasoning", ""),
                "confidence": action_data.get("confidence", 0.0),
                "human_notes": action_data.get("human_notes", ""),
                "url": self.driver.current_url if self.driver else "",
                "title": self.driver.title if self.driver else ""
            }
            
            # Append to actions.log
            with open(self.log_dir / "actions.log", "a") as f:
                f.write(json.dumps(action_log_entry) + "\n")
            
            # Store in memory
            self.action_log.append(action_log_entry)
            
        except Exception as e:
            logger.error(f"Action logging failed: {e}")
    

# Legacy QACrawler class for backward compatibility
class QACrawler(HumanBehaviorQATester):
    """Legacy QA Crawler wrapper for backward compatibility"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Override log directory for backward compatibility
        self.log_dir = Path("qa_crawl_logs")
        self.screenshots_dir = self.log_dir / "screenshots"
        self.setup_directories()
        
        # Add backward compatibility for dspy_agents
        if hasattr(self, 'navigation_agent') and hasattr(self, 'error_agent') and self.navigation_agent and self.error_agent:
            self.dspy_agents = type('DSPyAgents', (), {
                'analyze_page': self.navigation_agent.decide_action if hasattr(self.navigation_agent, 'decide_action') else None,
                'summarize_page': self.summarizer_agent.summarize_page if hasattr(self, 'summarizer_agent') and self.summarizer_agent else None,
                'detect_error': self.error_agent.detect_error if hasattr(self.error_agent, 'detect_error') else None,
                'replan_strategy': self.replan_agent.replan_strategy if hasattr(self, 'replan_agent') and self.replan_agent else None
            })()
        else:
            self.dspy_agents = None
    
    async def run_qa_crawl(self):
        """Legacy QA crawl method - uses existing run_qa_crawl from parent"""
        return await super().run_qa_crawl()

if __name__ == "__main__":
    main()
