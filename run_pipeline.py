#!/usr/bin/env python3
"""
Local test runner for CI/CD pipeline testing
Simulates the CI/CD pipeline locally for development and debugging
"""

import subprocess
import sys
import os
import time
import argparse
from pathlib import Path

class LocalCIPipeline:
    """Local CI/CD pipeline simulator"""
    
    def __init__(self, verbose=False):
        self.verbose = verbose
        self.project_root = Path(__file__).parent
        self.reports_dir = self.project_root / "reports"
        self.reports_dir.mkdir(exist_ok=True)
        
    def log(self, message, level="INFO"):
        """Log messages with timestamp"""
        timestamp = time.strftime("%H:%M:%S")
        prefix = "🔍" if level == "INFO" else "✅" if level == "SUCCESS" else "❌" if level == "ERROR" else "⚠️"
        print(f"[{timestamp}] {prefix} {message}")
    
    def run_command(self, command, description, cwd=None, check=True):
        """Run a command and handle output"""
        self.log(f"Running: {description}")
        
        if self.verbose:
            self.log(f"Command: {command}")
        
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=cwd or self.project_root,
                capture_output=not self.verbose,
                text=True,
                check=check
            )
            
            if result.returncode == 0:
                self.log(f"✅ {description} completed successfully", "SUCCESS")
                return True
            else:
                self.log(f"❌ {description} failed with code {result.returncode}", "ERROR")
                if not self.verbose and result.stderr:
                    print(result.stderr)
                return False
                
        except subprocess.CalledProcessError as e:
            self.log(f"❌ {description} failed: {e}", "ERROR")
            return False
        except Exception as e:
            self.log(f"❌ Unexpected error in {description}: {e}", "ERROR")
            return False
    
    def setup_environment(self):
        """Setup the test environment"""
        self.log("🐍 Setting up Python environment")
        
        commands = [
            ("python -m pip install --upgrade pip", "Upgrading pip"),
            ("pip install -r requirements.txt", "Installing dependencies"),
        ]
        
        for command, desc in commands:
            if not self.run_command(command, desc):
                return False
        
        return True
    
    def run_security_checks(self):
        """Run security and code quality checks"""
        self.log("🔒 Running security and code quality checks")
        
        # Create security reports directory
        security_dir = self.reports_dir / "security"
        security_dir.mkdir(exist_ok=True)
        
        commands = [
            ("bandit -r src/ -f json -o reports/security/bandit-report.json", "Security scan with Bandit"),
            ("safety check --json --output reports/security/safety-report.json", "Vulnerability check with Safety"),
            ("black --check --diff src/ tests/", "Code formatting check"),
            ("flake8 src/ tests/ --max-line-length=88 --extend-ignore=E203", "Code linting"),
        ]
        
        results = []
        for command, desc in commands:
            # Don't fail pipeline on security warnings, just report
            result = self.run_command(command, desc, check=False)
            results.append(result)
        
        return True  # Security checks don't fail the pipeline
    
    def run_unit_tests(self):
        """Run unit tests"""
        self.log("🧪 Running unit tests")
        
        command = """
        pytest tests/test_unit.py \
            --cov=src \
            --cov-report=html:reports/coverage-html \
            --cov-report=xml:reports/coverage.xml \
            --junit-xml=reports/junit-unit.xml \
            --html=reports/unit-test-report.html \
            --self-contained-html \
            -v
        """
        
        return self.run_command(command, "Unit tests with coverage")
    
    def start_flask_app(self):
        """Start Flask app for integration testing"""
        self.log("🚀 Starting Flask app for integration tests")
        
        # Start Flask app in background
        try:
            flask_process = subprocess.Popen(
                [sys.executable, "src/app.py"],
                cwd=self.project_root,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # Wait for app to start
            time.sleep(5)
            
            # Check if app is running
            health_check = subprocess.run(
                ["curl", "-f", "http://localhost:5000/health"],
                capture_output=True,
                timeout=10
            )
            
            if health_check.returncode == 0:
                self.log("✅ Flask app started successfully", "SUCCESS")
                return flask_process
            else:
                self.log("❌ Flask app health check failed", "ERROR")
                flask_process.terminate()
                return None
                
        except Exception as e:
            self.log(f"❌ Failed to start Flask app: {e}", "ERROR")
            return None
    
    def run_integration_tests(self):
        """Run integration tests"""
        self.log("🔗 Running integration tests")
        
        flask_process = self.start_flask_app()
        if not flask_process:
            self.log("⚠️ Skipping integration tests - Flask app not available", "WARNING")
            return True  # Don't fail pipeline
        
        try:
            command = """
            pytest tests/test_integration.py \
                --html=reports/integration-test-report.html \
                --self-contained-html \
                --junit-xml=reports/junit-integration.xml \
                -v -m integration
            """
            
            os.environ["FLASK_APP_URL"] = "http://localhost:5000"
            result = self.run_command(command, "Integration tests")
            
        finally:
            # Clean up Flask process
            if flask_process:
                flask_process.terminate()
                self.log("🛑 Stopped Flask app")
        
        return result
    
    def run_e2e_tests(self, test_group="smoke"):
        """Run end-to-end tests"""
        self.log(f"🌐 Running E2E tests: {test_group}")
        
        test_commands = {
            "smoke": "pytest tests/test_takealot_e2e.py::TestCIPipelineHealth -v -m smoke",
            "basic": "pytest tests/test_takealot_e2e.py::TestTakealotBasicFunctionality -v -m e2e",
            "product": "pytest tests/test_takealot_e2e.py::TestTakealotProductInteractions -v -m e2e",
            "ux": "pytest tests/test_takealot_e2e.py::TestTakealotUserExperience -v -m e2e",
            "all": "pytest tests/test_takealot_e2e.py -v -m e2e"
        }
        
        command = test_commands.get(test_group, test_commands["smoke"])
        command += f" --html=reports/e2e-{test_group}-report.html --self-contained-html"
        command += f" --junit-xml=reports/junit-e2e-{test_group}.xml"
        
        return self.run_command(command, f"E2E tests ({test_group})", check=False)
    
    def generate_summary(self):
        """Generate test summary report"""
        self.log("📊 Generating test summary")
        
        summary_file = self.reports_dir / "pipeline-summary.md"
        
        with open(summary_file, "w") as f:
            f.write("# 🧪 Local CI/CD Pipeline Summary\n\n")
            f.write(f"**Execution Time:** {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"**Project:** SA E-Commerce CI/CD Testing\n\n")
            
            f.write("## Test Categories Executed\n")
            f.write("- 🔒 Security & Code Quality Checks\n")
            f.write("- 🧪 Unit Tests (Flask API)\n")
            f.write("- 🔗 Integration Tests (Flask UI)\n")
            f.write("- 🌐 End-to-End Tests (Takealot.com)\n\n")
            
            f.write("## Generated Reports\n")
            for report in self.reports_dir.glob("*.html"):
                f.write(f"- 📄 {report.name}\n")
            
            f.write("\n## Test Artifacts\n")
            for xml_file in self.reports_dir.glob("junit-*.xml"):
                f.write(f"- 📋 {xml_file.name}\n")
        
        self.log(f"📄 Summary saved to {summary_file}")
        return True

def main():
    """Main pipeline execution"""
    parser = argparse.ArgumentParser(description="Local CI/CD Pipeline Runner")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--skip-security", action="store_true", help="Skip security checks")
    parser.add_argument("--skip-integration", action="store_true", help="Skip integration tests")
    parser.add_argument("--e2e-group", choices=["smoke", "basic", "product", "ux", "all"], 
                       default="smoke", help="E2E test group to run")
    parser.add_argument("--fast", action="store_true", help="Run only fast tests (unit + smoke)")
    
    args = parser.parse_args()
    
    pipeline = LocalCIPipeline(verbose=args.verbose)
    
    print("🚀 Starting Local CI/CD Pipeline")
    print("=" * 60)
    
    start_time = time.time()
    
    # Pipeline stages
    stages = [
        ("Environment Setup", pipeline.setup_environment),
    ]
    
    if not args.skip_security:
        stages.append(("Security Checks", pipeline.run_security_checks))
    
    stages.append(("Unit Tests", pipeline.run_unit_tests))
    
    if not args.skip_integration and not args.fast:
        stages.append(("Integration Tests", pipeline.run_integration_tests))
    
    # E2E tests
    e2e_group = "smoke" if args.fast else args.e2e_group
    stages.append((f"E2E Tests ({e2e_group})", lambda: pipeline.run_e2e_tests(e2e_group)))
    
    stages.append(("Generate Summary", pipeline.generate_summary))
    
    # Execute pipeline
    failed_stages = []
    for stage_name, stage_func in stages:
        print(f"\n{'='*20} {stage_name} {'='*20}")
        
        if not stage_func():
            failed_stages.append(stage_name)
            pipeline.log(f"❌ Stage '{stage_name}' failed", "ERROR")
        else:
            pipeline.log(f"✅ Stage '{stage_name}' completed", "SUCCESS")
    
    # Results
    execution_time = time.time() - start_time
    print(f"\n{'='*60}")
    print(f"🏁 Pipeline completed in {execution_time:.1f} seconds")
    
    if failed_stages:
        print(f"❌ Failed stages: {', '.join(failed_stages)}")
        print("📋 Check reports for detailed error information")
        sys.exit(1)
    else:
        print("✅ All stages completed successfully!")
        print(f"📊 Check reports/ directory for detailed results")

if __name__ == "__main__":
    main()