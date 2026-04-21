import json
import subprocess
import os
from utils.logger import logger

class SecurityScanner:
    def __init__(self, repo_path: str):
        self.repo_path = repo_path
        self.vulnerabilities = []
        self.summary = {"critical": 0, "high": 0, "medium": 0, "low": 0}

    def run(self):
        self._scan_python()
        self._scan_node()
        return {
            "vulnerabilities": self.vulnerabilities,
            "summary": self.summary
        }

    def _scan_python(self):
        req_file = os.path.join(self.repo_path, "requirements.txt")
        if not os.path.exists(req_file):
            logger.info("No requirements.txt found, skipping Python scan.")
            return

        logger.info("Running safety check on requirements.txt")
        try:
            result = subprocess.run(
                ["safety", "check", "-r", req_file, "--json"],
                capture_output=True,
                text=True,
                timeout=120
            )
            if result.returncode == 0:
                logger.info("Safety found no vulnerabilities.")
                return

            try:
                data = json.loads(result.stdout)
            except json.JSONDecodeError:
                logger.error(f"Failed to parse safety output: {result.stdout[:200]}")
                return

            for vuln in data.get("vulnerabilities", []):
                severity = vuln.get("severity", "low").lower()
                self.summary[severity] = self.summary.get(severity, 0) + 1

                self.vulnerabilities.append({
                    "id": vuln.get("vulnerability_id", ""),
                    "package": vuln.get("package_name", ""),
                    "severity": severity,
                    "description": vuln.get("advisory", "No description available."),
                    "fix_recommendation": vuln.get("fixed_versions", "Upgrade to latest version.")
                })
        except subprocess.TimeoutExpired:
            logger.error("Safety scan timed out")
        except Exception as e:
            logger.exception(f"Error during Python scan: {e}")

    def _scan_node(self):
        pkg_file = os.path.join(self.repo_path, "package.json")
        if not os.path.exists(pkg_file):
            logger.info("No package.json found, skipping Node scan.")
            return

        logger.info("Running npm audit --json")
        try:
            subprocess.run(
                ["npm", "install", "--package-lock-only", "--silent"],
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                timeout=180
            )

            result = subprocess.run(
                ["npm", "audit", "--json"],
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                timeout=180
            )
            
            if not result.stdout.strip():
                logger.info("npm audit returned empty output")
                return

            try:
                data = json.loads(result.stdout)
            except json.JSONDecodeError:
                logger.error(f"Failed to parse npm audit output: {result.stdout[:200]}")
                return

            vulnerabilities = data.get("vulnerabilities", {})
            
            for pkg_name, vuln_data in vulnerabilities.items():
                if not isinstance(vuln_data, dict):
                    continue

                # Severidade (normalizar moderate → medium)
                severity = vuln_data.get("severity", "low").lower()
                if severity == "moderate":
                    severity = "medium"
                if severity not in self.summary:
                    severity = "low"
                self.summary[severity] += 1

                # Nome do pacote
                package = vuln_data.get("name") or pkg_name

                # Descrição (primeiro item do array "via")
                description = "No description available."
                via = vuln_data.get("via", [])
                if isinstance(via, list) and len(via) > 0:
                    first = via[0]
                    if isinstance(first, dict):
                        description = first.get("title") or description

                # Recomendação de correção
                fix_avail = vuln_data.get("fixAvailable")
                if isinstance(fix_avail, dict):
                    ver = fix_avail.get("version", "latest")
                    pkg = fix_avail.get("name", package)
                    recommendation = f"Upgrade {pkg} to version {ver} or later. Run `npm audit fix`."
                elif fix_avail is True:
                    recommendation = "Run `npm audit fix` to upgrade to a non-vulnerable version."
                else:
                    recommendation = "No automated fix available. Review advisory for manual steps."

                self.vulnerabilities.append({
                    "id": f"NPM-{pkg_name}",
                    "package": package,
                    "severity": severity,
                    "description": description,
                    "fix_recommendation": recommendation
                })

            logger.info(f"Node scan found {len(self.vulnerabilities)} vulnerabilities")
            
        except subprocess.TimeoutExpired:
            logger.error("npm audit timed out")
        except Exception as e:
            logger.exception(f"Error during Node scan: {e}")
