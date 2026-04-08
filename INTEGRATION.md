# BuildGenie-RL: Website Integration Guide

This guide provides technical instructions for developers wanting to embed the **BuildGenie Systems Architect** into their own web applications or platforms.

---

## 🏗️ Option 1: The BuildGenie Widget (Recommended)

The easiest way to integrate BuildGenie is via our lightweight Javascript widget. It creates an isolated iframe with a premium gloss effect.

### 1. Include the Script
Add the following scripts to your HTML `<head>` or before the closing `</body>` tag:

```html
<script src="path/to/buildgenie-widget.js" defer></script>
```

### 2. Add the Target Container
Define where you want the architect to appear:

```html
<div id="buildgenie-root" data-base-url="http://127.0.0.1:8013"></div>
```

### ⚙️ Widget Configuration
The widget supports the following data-attributes:

| Attribute | Description | Default |
| :--- | :--- | :--- |
| `data-base-url` | The URL of your BuildGenie FastAPI server. | `http://127.0.0.1:8013` |
| `data-height` | Height of the widget iframe. | `600px` |
| `data-theme` | 'dark' or 'light' (coming soon). | `dark` |

---

## 📡 Option 2: REST API Integration (Advanced)

If you wish to build a custom UI, you can interact directly with the BuildGenie Inference Server.

### Reset Environment
`POST /reset`
Initialize a new simulation session.

**Request Body:**
```json
{
  "task_id": "hard",
  "project_description": "Scalable social network mapping"
}
```

### Step Execution
`POST /step`
Submit an agent action and receive the next observation and reward.

**Request Body:**
```json
{
  "action": {
    "action_type": "architecture",
    "summary": "Distributed Kafka Ingestion",
    "rationale": "Mapping billion-scale events required decoupling.",
    "decisions": ["Kafka Cluster", "Redis L2 Cache"],
    "quality_score": 0.9
  }
}
```

---

## 🎨 Global Styling & Themes

The dashboard uses a CSS variable-based design system. You can override these in your host application to match your brand:

```css
:root {
  --bg-primary: #0a0a0f;
  --accent-blue: #3b82f6;
  --glass-effect: rgba(255, 255, 255, 0.05);
}
```

---

## 📜 Support
For integration support or custom task configurations, please open an issue in the repository or consult the `walkthrough.md`.
