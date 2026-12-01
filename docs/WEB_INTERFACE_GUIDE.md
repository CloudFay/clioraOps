# ClioraOps Web Interface (Gradio)

**Version:** 0.3.1  
**Status:** Experimental

The web interface provides a browser-based alternative to the CLI, making ClioraOps accessible without terminal access.

---

## Overview

The Gradio-powered web interface allows you to interact with ClioraOps through a modern, user-friendly UI instead of the terminal. Perfect for:

- **Demonstrations**: Show ClioraOps to teams without requiring terminal knowledge
- **Accessibility**: Enable users who prefer graphical interfaces
- **Testing**: Validate responses in a controlled web environment
- **Sharing**: Optionally create a public Gradio URL; this is disabled by default

---

## Quick Start

### 1. Launch the Web Interface

```bash
# Clone and setup
cd clioraOps
python3 -m venv venv && source venv/bin/activate
pip install -e .

# Run the web interface
python clioraOps_cli/web_interface.py
```

The interface listens on `127.0.0.1:7860` by default. Open:

```text
http://127.0.0.1:7860
```

---

## Features

### Mode Selection
Switch between **Beginner** and **Architect** modes directly in the UI:
- **Beginner**: Analogies, simple explanations, safety warnings
- **Architect**: Technical depth, production patterns, trade-offs

### Chat Interface
- Ask questions naturally (e.g., "What is Kubernetes?")
- Generate commands (e.g., "show me running containers")
- Built-in examples for quick exploration

### Built-in Examples
Quick-start prompts:
- `try docker ps` - Execute explicit commands
- `design microservices` - Create architecture diagrams
- `what is Kubernetes?` - Get explanations
- `explain CI/CD` - Learn DevOps concepts

---

## Configuration

The web interface respects the same configuration as the CLI:

```bash
# Environment variables
export GEMINI_API_KEY="your-key"
python clioraOps_cli/web_interface.py

# Or with multiple providers
export GEMINI_API_KEY="..."
export OPENAI_API_KEY="..."
python clioraOps_cli/web_interface.py
```

---

## Deployment Options

### Local Development

```bash
python clioraOps_cli/web_interface.py
# Accessible at http://127.0.0.1:7860 from this machine
```

### Remote Development Access

The current interface always binds to `127.0.0.1`; it does not support a
`--server_name` command-line option or direct connections from other machines.
For temporary access to an instance running on a remote host, start the app
there:

```bash
python clioraOps_cli/web_interface.py
```

Then, from your local machine, create an SSH tunnel (replace `user@server`):

```bash
ssh -N -L 7860:127.0.0.1:7860 user@server
```

Open `http://127.0.0.1:7860` locally while the tunnel is running. This does not
change the app's bind address.

### Public Gradio Sharing (Not for Production)

```python
# Explicitly creates a public Gradio sharing URL:
web.launch(share=True)
```

The app's default is `share=False`. Setting `share=True` creates a separate
public tunnel; binding the local server to `127.0.0.1` does **not** make that
tunnel private. Treat the generated URL as public. The interface has no
built-in authentication, so do not enable sharing for sensitive data or
production use.

### Production Deployment

The interface is experimental and has no built-in authentication. Do not expose
it directly to a network or rely on localhost binding as authentication. For a
production deployment, place it behind an authenticated HTTPS reverse proxy or
another access gateway, restrict network access, and configure the proxy for
Gradio's HTTP/WebSocket traffic. The proxy should connect to
`http://127.0.0.1:7860`; do not enable `share=True`.
Standard Docker port publishing is not supported by this configuration because
the app listens on loopback inside the container.

---

## Usage Examples

### Example 1: Ask a Question

1. Select **Beginner** mode
2. Type: "What are microservices?"
3. Click **Send**
4. View AI-powered explanation

### Example 2: Generate a Command

1. Select **Beginner** mode
2. Type: "show me all running docker containers"
3. Click **Send**
4. ClioraOps generates: `docker ps -a`
5. Review and copy the command

### Example 3: Switch Modes

1. Select **Architect** mode
2. Type: "explain Kubernetes architecture"
3. Receive more technical, detailed response
4. Use for production design discussions

---

## Troubleshooting

### Port 7860 Already in Use

```bash
# Kill existing process
lsof -i :7860 | awk 'NR!=1 {print $2}' | xargs kill -9

# Or specify a different port
# (Modify web_interface.py line 84: server_port=7861)
```

### AI Provider Not Available

```bash
# Verify environment variables
echo $GEMINI_API_KEY

# Or set them:
export GEMINI_API_KEY="your-key"
python clioraOps_cli/web_interface.py
```

### Gradio Not Installed

```bash
pip install -e .  # Includes gradio>=4.0.0
```

---

## Security Considerations

### Local Development

The default bind address is loopback (`127.0.0.1`) and public sharing is
disabled. This limits direct network access to the local machine; it does not
authenticate users or protect against other users or processes on that machine.

### Public Sharing

Enabling `share=True` creates a public Gradio tunnel independently of the
loopback bind address. Anyone who can reach the sharing URL may be able to use
the interface. The application does not add authentication to that URL.

### Remote or Production Deployment

Use an SSH tunnel for temporary individual access. For a team or production
deployment, use an authenticated HTTPS reverse proxy or access gateway, apply
network restrictions and rate limits, and keep API keys in environment
variables. The proxy must be configured for Gradio's HTTP/WebSocket traffic.
Localhost binding alone is not authentication.

For example, an nginx reverse proxy can terminate TLS and require HTTP Basic
authentication before forwarding requests to the loopback-bound app. Configure
valid certificate paths and provision the password file securely:

```nginx
server {
    listen 443 ssl;
    server_name your-domain.com;

    ssl_certificate /path/to/cert;
    ssl_certificate_key /path/to/key;

    location / {
        auth_basic "ClioraOps";
        auth_basic_user_file /etc/nginx/.htpasswd;

        proxy_pass http://127.0.0.1:7860;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

## Limitations

- Gradio interface is single-threaded (one user at a time recommended)
- For multi-user access, consider Docker + load balancing
- Command execution is captured via stdout redirection (some edge cases may differ from CLI)

---

## Advanced: Custom Configuration

Edit `web_interface.py` to customize:

```python
# Change port
def launch(self, share=False):
    interface = self.create_interface()
    interface.launch(
        server_name="127.0.0.1",
        server_port=7861,  # Change here
        share=share
    )

# Add custom styling
with gr.Blocks(theme=gr.themes.Soft()) as interface:
    # ... rest of interface

# WebInterface.launch does not expose an authentication option.
# Configure authentication at a trusted reverse proxy or access gateway.
```

---

## Comparison: CLI vs Web Interface

| Feature | CLI | Web |
|---------|-----|-----|
| **Speed** | ⚡⚡⚡ Fast | ⚡⚡ Moderate |
| **Accessibility** | Terminal required | Browser only |
| **Multi-user** | No | Limited (single thread) |
| **Scripting** | ✅ Yes | ❌ No |
| **Mobile Access** | ❌ No | ✅ Yes |
| **Remote Access** | SSH required | SSH tunnel or authenticated reverse proxy |

---

## Next Steps

- Run `python clioraOps_cli/web_interface.py` to start
- Visit examples in the interface
- For production, see [Deployment Guide](./DEPLOYMENT_GUIDE.md)

---

**Need help?** Open an issue on [GitHub](https://github.com/CloudFay/clioraOps/issues)
