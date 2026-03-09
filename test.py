import asyncio
import aiohttp
import time
from typing import Dict, Any
import statistics


class PerformanceTester:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        
    async def get_question(self, session: aiohttp.ClientSession, 
                          candidate_num: int = 3, 
                          question_length: int = 5000,
                          language: str = 'en') -> Dict[str, Any]:
        """Get question"""
        start_time = time.time()
        try:
            async with session.post(
                f"{self.base_url}/get_question",
                json={
                    "candidate_num": candidate_num,
                    "question_length": question_length,
                    "language": language
                }
            ) as response:
                data = await response.json()
                elapsed = time.time() - start_time
                return {
                    "success": response.status == 200,
                    "data": data,
                    "latency": elapsed
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "latency": time.time() - start_time
            }
    
    async def verify_answer(self, session: aiohttp.ClientSession,
                           token: str,
                           answer: str) -> Dict[str, Any]:
        """Verify answer"""
        start_time = time.time()
        try:
            async with session.post(
                f"{self.base_url}/verify_answer",
                json={
                    "token": token,
                    "answer": answer
                }
            ) as response:
                data = await response.json()
                elapsed = time.time() - start_time
                return {
                    "success": response.status == 200,
                    "data": data,
                    "latency": elapsed
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "latency": time.time() - start_time
            }
    
    async def run_full_test(self, session: aiohttp.ClientSession) -> Dict[str, Any]:
        """Full test flow: get question -> get correct answer -> verify"""
        result = await self.get_question(session)
        
        if not result["success"]:
            return {
                "step": "get_question",
                "success": False,
                "error": result.get("error"),
                "latency": result["latency"]
            }
        
        token = result["data"]["token"]
        correct_answer = result["data"]["correct_answer"]
        verify_result = await self.verify_answer(session, token, correct_answer)
        
        return {
            "step": "full_flow",
            "token_acquired": True,
            "success": verify_result.get("success", False),
            "correct": verify_result.get("data", {}).get("correct", False),
            "get_question_latency": result["latency"],
            "verify_answer_latency": verify_result["latency"],
            "total_latency": result["latency"] + verify_result["latency"]
        }
    
    async def get_stats(self, session: aiohttp.ClientSession) -> Dict[str, Any]:
        """Get statistics"""
        try:
            async with session.get(f"{self.base_url}/stats") as response:
                data = await response.json()
                return {"success": True, "data": data}
        except Exception as e:
            return {"success": False, "error": str(e)}


async def test_concurrency(num_requests: int = 1000):
    """Test concurrent performance"""
    tester = PerformanceTester()
    
    print(f"\n{'='*60}")
    print(f"Starting test: {num_requests} concurrent requests")
    print(f"{'='*60}\n")
    
    start_time = time.time()
    
    async with aiohttp.ClientSession() as session:
        tasks = [tester.run_full_test(session) for _ in range(num_requests)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
    
    total_time = time.time() - start_time
    
    success_results = [r for r in results if isinstance(r, dict) and r.get("success", False)]
    failed_results = [r for r in results if isinstance(r, dict) and not r.get("success", False)]
    
    latencies = [r["total_latency"] for r in success_results]
    question_latencies = [r["get_question_latency"] for r in success_results]
    verify_latencies = [r["verify_answer_latency"] for r in success_results]
    
    print(f"\n{'='*60}")
    print("Test Results Summary")
    print(f"{'='*60}")
    print(f"Total requests: {num_requests}")
    print(f"Success count: {len(success_results)}")
    print(f"Failed count: {len(failed_results)}")
    print(f"Success rate: {len(success_results)/num_requests*100:.2f}%")
    print(f"Total time: {total_time:.2f} seconds")
    print(f"Throughput: {num_requests/total_time:.2f} requests/sec")
    
    if latencies:
        print(f"\n--- Latency Analysis (seconds) ---")
        print(f"Total latency - avg: {statistics.mean(latencies)*1000:.2f}ms, "
              f"median: {statistics.median(latencies)*1000:.2f}ms, "
              f"max: {max(latencies)*1000:.2f}ms, "
              f"min: {min(latencies)*1000:.2f}ms, "
              f"stdev: {statistics.stdev(latencies)*1000:.2f}ms")
        
        print(f"\nGet question - avg: {statistics.mean(question_latencies)*1000:.2f}ms, "
              f"median: {statistics.median(question_latencies)*1000:.2f}ms")
        
        print(f"\nVerify answer - avg: {statistics.mean(verify_latencies)*1000:.2f}ms, "
              f"median: {statistics.median(verify_latencies)*1000:.2f}ms")
        
        success_rate = len(success_results) / num_requests * 100
        print(f"\nVerification success rate: {success_rate:.2f}%")


async def test_functionality():
    """Functional test"""
    tester = PerformanceTester()
    
    print(f"\n{'='*60}")
    print("Functional Test")
    print(f"{'='*60}\n")
    
    async with aiohttp.ClientSession() as session:
        print("Test 1: Get question")
        result = await tester.get_question(session)
        print(f"  Status: {'Success' if result['success'] else 'Failed'}")
        print(f"  Latency: {result['latency']*1000:.2f}ms")
        if result['success']:
            print(f"  Token: {result['data']['token'][:8]}...")
            print(f"  Question length: {len(result['data']['question'])} chars")
            print(f"  Option count: {len(result['data']['candidate_answer'])}")
            
            token = result['data']['token']
            correct_answer = result['data']['correct_answer']
            
            print("\nTest 2: Verify answer (correct)")
            verify_result = await tester.verify_answer(session, token, correct_answer)
            print(f"  Status: {'Success' if verify_result['success'] else 'Failed'}")
            print(f"  Latency: {verify_result['latency']*1000:.2f}ms")
            print(f"  Result: {verify_result['data'].get('message', 'No message')}")
            
            print("\nTest 3: Verify answer (wrong)")
            wrong_verify = await tester.verify_answer(session, token, "wrong_answer")
            print(f"  Status: {'Success' if wrong_verify['success'] else 'Failed'}")
            print(f"  Result: {wrong_verify['data'].get('message', 'No message')}")
        
        print("\nTest 4: Verify expired token")
        expired_verify = await tester.verify_answer(session, "invalid-token-12345", "answer")
        print(f"  Status: {'Success' if expired_verify['success'] else 'Failed'}")
        print(f"  Result: {expired_verify['data'].get('message', 'No message')}")
        
        print("\nTest 5: Get statistics")
        stats_result = await tester.get_stats(session)
        if stats_result['success']:
            print(f"  Total attempts: {stats_result['data']['total_attempts']}")
            print(f"  Total success: {stats_result['data']['total_success']}")
            print(f"  Total reject: {stats_result['data']['total_reject']}")


async def main():
    """Main function"""
    print("\n" + "="*60)
    print("AI Verification System Performance Test")
    print("="*60)
    
    try:
        await test_functionality()
        await test_concurrency(1000)
    except Exception as e:
        print(f"\nTest failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
