"""SkillZen AI - Entry Point"""
import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

def main():
    from app import create_app
    app = create_app()
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 5001))
    
    print("\n" + "="*70)
    print("🚀 SkillZen AI Server Starting...")
    print("="*70)
    print(f"📍 URL: http://localhost:{port}")
    print("="*70 + "\n")
    
    app.run(host=host, port=port, debug=True)

if __name__ == '__main__':
    main()
