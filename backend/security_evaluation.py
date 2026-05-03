"""
Security Evaluation and Attack Simulation Module
Tests the DLP system against various attack scenarios
"""

import hashlib
import time
import random
import string
from typing import Dict, List, Tuple
from dataclasses import dataclass
from crypto_core import SHA3DLP, KeyManager


@dataclass
class TestResult:
    """Result of a security test"""
    test_name: str
    passed: bool
    duration_ms: float
    details: str
    recommendation: str


class SecurityEvaluator:
    """
    Evaluates the security of the DLP system through simulated attacks
    """
    
    def __init__(self):
        self.dlp = SHA3DLP(variant="sha3_256")
        self.key_manager = KeyManager()
        self.results: List[TestResult] = []
    
    def test_hash_collision_resistance(self, iterations: int = 1000) -> TestResult:
        """
        Test SHA-3 collision resistance by hashing random data
        """
        start_time = time.time()
        hashes_seen = set()
        
        for i in range(iterations):
            # Generate random data
            data = ''.join(random.choices(string.ascii_letters + string.digits, k=100))
            result = self.dlp.hash_string(data)
            
            # Check for collision
            if result.hash_value in hashes_seen:
                duration = (time.time() - start_time) * 1000
                return TestResult(
                    test_name="Hash Collision Resistance",
                    passed=False,
                    duration_ms=duration,
                    details=f"Collision found after {i} iterations",
                    recommendation="CRITICAL: SHA-3 implementation may be compromised"
                )
            
            hashes_seen.add(result.hash_value)
        
        duration = (time.time() - start_time) * 1000
        return TestResult(
            test_name="Hash Collision Resistance",
            passed=True,
            duration_ms=duration,
            details=f"No collisions found in {iterations} iterations",
            recommendation="SHA-3 collision resistance is functioning correctly"
        )
    
    def test_preimage_resistance(self, target_hash: str, iterations: int = 10000) -> TestResult:
        """
        Test SHA-3 preimage resistance by attempting to find input for a given hash
        """
        start_time = time.time()
        
        for i in range(iterations):
            # Generate random data
            data = ''.join(random.choices(string.ascii_letters + string.digits, k=50))
            result = self.dlp.hash_string(data)
            
            # Check if we found preimage
            if result.hash_value == target_hash:
                duration = (time.time() - start_time) * 1000
                return TestResult(
                    test_name="Preimage Resistance",
                    passed=False,
                    duration_ms=duration,
                    details=f"Preimage found after {i} iterations: {data}",
                    recommendation="CRITICAL: SHA-3 preimage resistance failed"
                )
        
        duration = (time.time() - start_time) * 1000
        return TestResult(
            test_name="Preimage Resistance",
            passed=True,
            duration_ms=duration,
            details=f"No preimage found in {iterations} iterations",
            recommendation="SHA-3 preimage resistance is functioning correctly"
        )
    
    def test_constant_time_comparison(self) -> TestResult:
        """
        Test that hash comparison is constant-time to prevent timing attacks
        """
        start_time = time.time()
        
        # Generate two different hashes
        hash1 = self.dlp.hash_string("test_data_1").hash_value
        hash2 = self.dlp.hash_string("test_data_2").hash_value
        
        # Measure comparison time for matching hashes
        match_times = []
        for _ in range(1000):
            t0 = time.perf_counter()
            self.dlp.compare_hashes(hash1, hash1)
            match_times.append(time.perf_counter() - t0)
        
        # Measure comparison time for non-matching hashes
        no_match_times = []
        for _ in range(1000):
            t0 = time.perf_counter()
            self.dlp.compare_hashes(hash1, hash2)
            no_match_times.append(time.perf_counter() - t0)
        
        avg_match = sum(match_times) / len(match_times)
        avg_no_match = sum(no_match_times) / len(no_match_times)
        
        duration = (time.time() - start_time) * 1000
        time_diff = abs(avg_match - avg_no_match)
        
        # Allow 10% variance
        passed = time_diff < (avg_match * 0.1)
        
        return TestResult(
            test_name="Constant-Time Comparison",
            passed=passed,
            duration_ms=duration,
            details=f"Match time: {avg_match*1e6:.2f}μs, No-match time: {avg_no_match*1e6:.2f}μs, Diff: {time_diff*1e6:.2f}μs",
            recommendation="PASS" if passed else "Implement constant-time comparison to prevent timing attacks"
        )
    
    def test_key_generation_strength(self) -> TestResult:
        """
        Test the strength of generated keys and salts
        """
        start_time = time.time()
        
        # Generate multiple salts and check for uniqueness
        salts = [self.key_manager.generate_salt() for _ in range(100)]
        salt_hashes = [hashlib.sha256(salt).hexdigest() for salt in salts]
        
        unique_salts = len(set(salt_hashes))
        passed = unique_salts == 100
        
        # Generate multiple master keys
        keys = [self.key_manager.generate_master_key() for _ in range(100)]
        key_hashes = [hashlib.sha256(key).hexdigest() for key in keys]
        
        unique_keys = len(set(key_hashes))
        passed = passed and (unique_keys == 100)
        
        duration = (time.time() - start_time) * 1000
        
        return TestResult(
            test_name="Key Generation Strength",
            passed=passed,
            duration_ms=duration,
            details=f"Unique salts: {unique_salts}/100, Unique keys: {unique_keys}/100",
            recommendation="PASS" if passed else "Key generation may have insufficient entropy"
        )
    
    def test_hash_determinism(self) -> TestResult:
        """
        Test that the same input always produces the same hash
        """
        start_time = time.time()
        
        test_data = "deterministic_test_string_12345"
        hashes = []
        
        for _ in range(10):
            result = self.dlp.hash_string(test_data)
            hashes.append(result.hash_value)
        
        all_same = len(set(hashes)) == 1
        duration = (time.time() - start_time) * 1000
        
        return TestResult(
            test_name="Hash Determinism",
            passed=all_same,
            duration_ms=duration,
            details=f"All 10 hashes identical: {all_same}, Hash: {hashes[0]}",
            recommendation="PASS" if all_same else "Hash function is not deterministic"
        )
    
    def test_avalanche_effect(self) -> TestResult:
        """
        Test the avalanche effect - small input changes should produce vastly different hashes
        """
        start_time = time.time()
        
        base_data = "avalanche_test_string"
        modified_data = base_data[:-1] + "X"  # Change last character
        
        hash1 = self.dlp.hash_string(base_data).hash_value
        hash2 = self.dlp.hash_string(modified_data).hash_value
        
        # Count differing bits
        diff_bits = sum(c1 != c2 for c1, c2 in zip(hash1, hash2))
        
        # For SHA-3-256, we expect significant differences (at least 50% of hex chars)
        passed = diff_bits >= len(hash1) * 0.5
        duration = (time.time() - start_time) * 1000
        
        return TestResult(
            test_name="Avalanche Effect",
            passed=passed,
            duration_ms=duration,
            details=f"Hamming distance: {diff_bits}/{len(hash1)} hex chars ({diff_bits/len(hash1)*100:.1f}%)",
            recommendation="PASS" if passed else "Avalanche effect is weak"
        )
    
    def test_file_hashing_consistency(self) -> TestResult:
        """
        Test that file hashing is consistent across multiple reads
        """
        import os
        import tempfile
        
        start_time = time.time()
        
        # Create a temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write("consistency_test_file_content_12345")
            temp_file = f.name
        
        try:
            hashes = []
            for _ in range(5):
                result = self.dlp.hash_file(temp_file)
                hashes.append(result.hash_value)
            
            all_same = len(set(hashes)) == 1
            duration = (time.time() - start_time) * 1000
            
            return TestResult(
                test_name="File Hashing Consistency",
                passed=all_same,
                duration_ms=duration,
                details=f"All 5 file hashes identical: {all_same}",
                recommendation="PASS" if all_same else "File hashing is inconsistent"
            )
        finally:
            os.unlink(temp_file)
    
    def test_salt_effectiveness(self) -> TestResult:
        """
        Test that salting produces different hashes for the same data
        """
        start_time = time.time()
        
        data = b"test_data_for_salting"
        salt1 = self.key_manager.generate_salt()
        salt2 = self.key_manager.generate_salt()
        
        hash1 = self.dlp.generate_fingerprint(data, salt1)
        hash2 = self.dlp.generate_fingerprint(data, salt2)
        
        # Salts should produce different hashes
        different = hash1 != hash2
        duration = (time.time() - start_time * 1000)
        
        return TestResult(
            test_name="Salt Effectiveness",
            passed=different,
            duration_ms=duration,
            details=f"Hashes with different salts are different: {different}",
            recommendation="PASS" if different else "Salting is not effective"
        )
    
    def test_large_file_handling(self) -> TestResult:
        """
        Test that the system can handle large files efficiently
        """
        import os
        import tempfile
        
        start_time = time.time()
        
        # Create a 10MB temporary file
        file_size_mb = 10
        with tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.txt') as f:
            f.write(os.urandom(file_size_mb * 1024 * 1024))
            temp_file = f.name
        
        try:
            hash_start = time.time()
            result = self.dlp.hash_file(temp_file)
            hash_duration = (time.time() - hash_start) * 1000
            
            # Should hash 10MB in reasonable time (< 1 second)
            passed = hash_duration < 1000
            duration = (time.time() - start_time) * 1000
            
            return TestResult(
                test_name="Large File Handling",
                passed=passed,
                duration_ms=duration,
                details=f"Hashed {file_size_mb}MB file in {hash_duration:.2f}ms",
                recommendation="PASS" if passed else "Large file hashing is too slow"
            )
        finally:
            os.unlink(temp_file)
    
    def run_all_tests(self) -> List[TestResult]:
        """
        Run all security evaluation tests
        """
        print("Running Security Evaluation Tests...")
        print("=" * 60)
        
        self.results = []
        
        # Run tests
        self.results.append(self.test_hash_collision_resistance())
        print(f"✓ Hash Collision Resistance: {'PASS' if self.results[-1].passed else 'FAIL'}")
        
        self.results.append(self.test_preimage_resistance(self.dlp.hash_string("target").hash_value))
        print(f"✓ Preimage Resistance: {'PASS' if self.results[-1].passed else 'FAIL'}")
        
        self.results.append(self.test_constant_time_comparison())
        print(f"✓ Constant-Time Comparison: {'PASS' if self.results[-1].passed else 'FAIL'}")
        
        self.results.append(self.test_key_generation_strength())
        print(f"✓ Key Generation Strength: {'PASS' if self.results[-1].passed else 'FAIL'}")
        
        self.results.append(self.test_hash_determinism())
        print(f"✓ Hash Determinism: {'PASS' if self.results[-1].passed else 'FAIL'}")
        
        self.results.append(self.test_avalanche_effect())
        print(f"✓ Avalanche Effect: {'PASS' if self.results[-1].passed else 'FAIL'}")
        
        self.results.append(self.test_file_hashing_consistency())
        print(f"✓ File Hashing Consistency: {'PASS' if self.results[-1].passed else 'FAIL'}")
        
        self.results.append(self.test_salt_effectiveness())
        print(f"✓ Salt Effectiveness: {'PASS' if self.results[-1].passed else 'FAIL'}")
        
        self.results.append(self.test_large_file_handling())
        print(f"✓ Large File Handling: {'PASS' if self.results[-1].passed else 'FAIL'}")
        
        print("=" * 60)
        
        return self.results
    
    def generate_report(self) -> str:
        """
        Generate a comprehensive security evaluation report
        """
        if not self.results:
            self.run_all_tests()
        
        report = []
        report.append("SECURITY EVALUATION REPORT")
        report.append("=" * 60)
        report.append(f"Date: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Total Tests: {len(self.results)}")
        report.append(f"Passed: {sum(1 for r in self.results if r.passed)}")
        report.append(f"Failed: {sum(1 for r in self.results if not r.passed)}")
        report.append("")
        
        report.append("DETAILED RESULTS:")
        report.append("-" * 60)
        
        for result in self.results:
            status = "✓ PASS" if result.passed else "✗ FAIL"
            report.append(f"\n{status} - {result.test_name}")
            report.append(f"  Duration: {result.duration_ms:.2f}ms")
            report.append(f"  Details: {result.details}")
            report.append(f"  Recommendation: {result.recommendation}")
        
        report.append("\n" + "=" * 60)
        
        # Overall assessment
        passed_count = sum(1 for r in self.results if r.passed)
        if passed_count == len(self.results):
            report.append("\nOVERALL ASSESSMENT: EXCELLENT")
            report.append("All security tests passed. The DLP system demonstrates strong cryptographic properties.")
        elif passed_count >= len(self.results) * 0.8:
            report.append("\nOVERALL ASSESSMENT: GOOD")
            report.append("Most security tests passed. Review failed tests for potential improvements.")
        else:
            report.append("\nOVERALL ASSESSMENT: NEEDS IMPROVEMENT")
            report.append("Multiple security tests failed. Immediate attention required for critical issues.")
        
        return "\n".join(report)


if __name__ == "__main__":
    evaluator = SecurityEvaluator()
    evaluator.run_all_tests()
    print("\n" + evaluator.generate_report())
