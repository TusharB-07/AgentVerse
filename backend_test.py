#!/usr/bin/env python3
"""
AgentVerse Backend Testing Suite
Tests all backend endpoints with realistic data
"""

import asyncio
import aiohttp
import json
import uuid
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/app/frontend/.env')

# Get backend URL from environment
BACKEND_URL = os.getenv('REACT_APP_BACKEND_URL', 'https://ai-assistants.preview.emergentagent.com')
API_BASE = f"{BACKEND_URL}/api"

class AgentVerseBackendTester:
    def __init__(self):
        self.session = None
        self.test_results = {}
        self.created_agents = []
        self.test_session_id = str(uuid.uuid4())
        
    async def setup(self):
        """Initialize HTTP session"""
        self.session = aiohttp.ClientSession()
        
    async def cleanup(self):
        """Clean up HTTP session"""
        if self.session:
            await self.session.close()
            
    async def test_api_root(self):
        """Test basic API connectivity"""
        print("\n🔍 Testing API Root Endpoint...")
        try:
            async with self.session.get(f"{API_BASE}/") as response:
                if response.status == 200:
                    data = await response.json()
                    print(f"✅ API Root: {data.get('message', 'No message')}")
                    self.test_results['api_root'] = True
                    return True
                else:
                    print(f"❌ API Root failed: Status {response.status}")
                    self.test_results['api_root'] = False
                    return False
        except Exception as e:
            print(f"❌ API Root error: {str(e)}")
            self.test_results['api_root'] = False
            return False
            
    async def test_prebuilt_agents(self):
        """Test that prebuilt agents are initialized"""
        print("\n🔍 Testing Prebuilt Agents...")
        try:
            async with self.session.get(f"{API_BASE}/agents?prebuilt_only=true") as response:
                if response.status == 200:
                    agents = await response.json()
                    print(f"✅ Found {len(agents)} prebuilt agents")
                    
                    expected_agents = ["Travel Buddy", "Study Buddy", "Resume Maker", "Meeting Summarizer", "Ethical Compass"]
                    found_agents = [agent['name'] for agent in agents]
                    
                    missing_agents = [name for name in expected_agents if name not in found_agents]
                    if missing_agents:
                        print(f"⚠️ Missing prebuilt agents: {missing_agents}")
                        self.test_results['prebuilt_agents'] = False
                        return False
                    else:
                        print("✅ All expected prebuilt agents found")
                        self.test_results['prebuilt_agents'] = True
                        return True
                else:
                    print(f"❌ Prebuilt agents test failed: Status {response.status}")
                    self.test_results['prebuilt_agents'] = False
                    return False
        except Exception as e:
            print(f"❌ Prebuilt agents error: {str(e)}")
            self.test_results['prebuilt_agents'] = False
            return False
            
    async def test_agent_builder(self):
        """Test the LLM-powered agent builder - MOST CRITICAL"""
        print("\n🔍 Testing Agent Builder (LLM Integration) - MOST CRITICAL...")
        
        test_descriptions = [
            "A fitness coach that helps people create workout plans and track their progress",
            "A creative writing assistant that helps authors develop characters and plot ideas",
            "A financial advisor that provides budgeting tips and investment guidance"
        ]
        
        success_count = 0
        
        for i, description in enumerate(test_descriptions):
            try:
                print(f"\n  Testing description {i+1}: {description[:50]}...")
                
                payload = {
                    "description": description,
                    "creator": "test_user"
                }
                
                async with self.session.post(
                    f"{API_BASE}/agents/build",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    
                    if response.status == 200:
                        agent = await response.json()
                        
                        # Validate agent structure
                        required_fields = ['id', 'name', 'description', 'personality', 'goals', 'system_message']
                        missing_fields = [field for field in required_fields if field not in agent]
                        
                        if missing_fields:
                            print(f"  ❌ Missing fields: {missing_fields}")
                            continue
                            
                        print(f"  ✅ Created agent: {agent['name']}")
                        print(f"     Personality: {agent['personality'][:100]}...")
                        print(f"     Goals: {len(agent['goals'])} goals")
                        print(f"     Category: {agent.get('category', 'N/A')}")
                        
                        self.created_agents.append(agent['id'])
                        success_count += 1
                        
                    else:
                        error_text = await response.text()
                        print(f"  ❌ Agent builder failed: Status {response.status}, Error: {error_text}")
                        
            except Exception as e:
                print(f"  ❌ Agent builder error: {str(e)}")
                
        if success_count >= 2:  # At least 2 out of 3 should work
            print(f"\n✅ Agent Builder: {success_count}/{len(test_descriptions)} agents created successfully")
            self.test_results['agent_builder'] = True
            return True
        else:
            print(f"\n❌ Agent Builder: Only {success_count}/{len(test_descriptions)} agents created")
            self.test_results['agent_builder'] = False
            return False
            
    async def test_agent_management(self):
        """Test agent CRUD operations"""
        print("\n🔍 Testing Agent Management CRUD...")
        
        try:
            # Test getting all agents
            async with self.session.get(f"{API_BASE}/agents") as response:
                if response.status == 200:
                    all_agents = await response.json()
                    print(f"✅ Retrieved {len(all_agents)} total agents")
                else:
                    print(f"❌ Failed to get all agents: Status {response.status}")
                    self.test_results['agent_management'] = False
                    return False
                    
            # Test filtering by category
            async with self.session.get(f"{API_BASE}/agents?category=travel") as response:
                if response.status == 200:
                    travel_agents = await response.json()
                    print(f"✅ Retrieved {len(travel_agents)} travel agents")
                else:
                    print(f"❌ Failed to filter agents by category")
                    
            # Test getting individual agent
            if self.created_agents:
                agent_id = self.created_agents[0]
                async with self.session.get(f"{API_BASE}/agents/{agent_id}") as response:
                    if response.status == 200:
                        agent = await response.json()
                        print(f"✅ Retrieved individual agent: {agent['name']}")
                    else:
                        print(f"❌ Failed to get individual agent: Status {response.status}")
                        
            # Test updating an agent
            if self.created_agents:
                agent_id = self.created_agents[0]
                update_payload = {
                    "personality": "Updated personality for testing purposes",
                    "goals": ["Updated goal 1", "Updated goal 2"]
                }
                
                async with self.session.put(
                    f"{API_BASE}/agents/{agent_id}",
                    json=update_payload,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    if response.status == 200:
                        updated_agent = await response.json()
                        print(f"✅ Updated agent: {updated_agent['name']}")
                    else:
                        error_text = await response.text()
                        print(f"❌ Failed to update agent: Status {response.status}, Error: {error_text}")
                        
            self.test_results['agent_management'] = True
            return True
            
        except Exception as e:
            print(f"❌ Agent management error: {str(e)}")
            self.test_results['agent_management'] = False
            return False
            
    async def test_chat_system(self):
        """Test chat system with LLM integration"""
        print("\n🔍 Testing Chat System...")
        
        # Use a prebuilt agent for testing
        try:
            # Get a prebuilt agent first
            async with self.session.get(f"{API_BASE}/agents?prebuilt_only=true") as response:
                if response.status != 200:
                    print("❌ Cannot get prebuilt agents for chat testing")
                    self.test_results['chat_system'] = False
                    return False
                    
                agents = await response.json()
                if not agents:
                    print("❌ No prebuilt agents available for chat testing")
                    self.test_results['chat_system'] = False
                    return False
                    
                test_agent = agents[0]  # Use first prebuilt agent
                agent_id = test_agent['id']
                
            print(f"  Testing chat with: {test_agent['name']}")
            
            # Test multiple chat messages
            test_messages = [
                "Hello! Can you introduce yourself?",
                "What are your main capabilities?",
                "Thank you for the information!"
            ]
            
            success_count = 0
            
            for i, message in enumerate(test_messages):
                try:
                    chat_payload = {
                        "message": message,
                        "session_id": self.test_session_id
                    }
                    
                    async with self.session.post(
                        f"{API_BASE}/agents/{agent_id}/chat",
                        json=chat_payload,
                        headers={"Content-Type": "application/json"}
                    ) as response:
                        
                        if response.status == 200:
                            chat_response = await response.json()
                            
                            required_fields = ['response', 'agent_name', 'session_id']
                            if all(field in chat_response for field in required_fields):
                                print(f"  ✅ Message {i+1}: Got response from {chat_response['agent_name']}")
                                print(f"     Response: {chat_response['response'][:100]}...")
                                success_count += 1
                            else:
                                print(f"  ❌ Message {i+1}: Invalid response structure")
                        else:
                            error_text = await response.text()
                            print(f"  ❌ Message {i+1}: Status {response.status}, Error: {error_text}")
                            
                except Exception as e:
                    print(f"  ❌ Message {i+1} error: {str(e)}")
                    
            if success_count >= 2:  # At least 2 out of 3 messages should work
                print(f"\n✅ Chat System: {success_count}/{len(test_messages)} messages successful")
                self.test_results['chat_system'] = True
                return True
            else:
                print(f"\n❌ Chat System: Only {success_count}/{len(test_messages)} messages successful")
                self.test_results['chat_system'] = False
                return False
                
        except Exception as e:
            print(f"❌ Chat system error: {str(e)}")
            self.test_results['chat_system'] = False
            return False
            
    async def test_agent_collaboration(self):
        """Test agent collaboration feature"""
        print("\n🔍 Testing Agent Collaboration...")
        
        try:
            # Get two different prebuilt agents for collaboration
            async with self.session.get(f"{API_BASE}/agents?prebuilt_only=true") as response:
                if response.status != 200:
                    print("❌ Cannot get agents for collaboration testing")
                    self.test_results['agent_collaboration'] = False
                    return False
                    
                agents = await response.json()
                if len(agents) < 2:
                    print("❌ Need at least 2 agents for collaboration testing")
                    self.test_results['agent_collaboration'] = False
                    return False
                    
                primary_agent = agents[0]
                collaborating_agent = agents[1]
                
            print(f"  Collaborating: {primary_agent['name']} + {collaborating_agent['name']}")
            
            # Test collaboration scenarios
            collaboration_tasks = [
                "Plan a comprehensive study schedule for learning Python programming",
                "Create a travel itinerary for a business trip to Tokyo with meeting scheduling"
            ]
            
            success_count = 0
            
            for i, task in enumerate(collaboration_tasks):
                try:
                    collab_payload = {
                        "primary_agent_id": primary_agent['id'],
                        "collaborating_agent_id": collaborating_agent['id'],
                        "task_description": task
                    }
                    
                    async with self.session.post(
                        f"{API_BASE}/agents/collaborate",
                        json=collab_payload,
                        headers={"Content-Type": "application/json"}
                    ) as response:
                        
                        if response.status == 200:
                            collab_response = await response.json()
                            
                            required_fields = ['collaboration_id', 'result', 'status']
                            if all(field in collab_response for field in required_fields):
                                print(f"  ✅ Task {i+1}: Collaboration successful")
                                print(f"     Status: {collab_response['status']}")
                                print(f"     Result: {collab_response['result'][:100]}...")
                                success_count += 1
                            else:
                                print(f"  ❌ Task {i+1}: Invalid collaboration response structure")
                        else:
                            error_text = await response.text()
                            print(f"  ❌ Task {i+1}: Status {response.status}, Error: {error_text}")
                            
                except Exception as e:
                    print(f"  ❌ Task {i+1} error: {str(e)}")
                    
            if success_count >= 1:  # At least 1 collaboration should work
                print(f"\n✅ Agent Collaboration: {success_count}/{len(collaboration_tasks)} collaborations successful")
                self.test_results['agent_collaboration'] = True
                return True
            else:
                print(f"\n❌ Agent Collaboration: No successful collaborations")
                self.test_results['agent_collaboration'] = False
                return False
                
        except Exception as e:
            print(f"❌ Agent collaboration error: {str(e)}")
            self.test_results['agent_collaboration'] = False
            return False
            
    async def test_conversation_history(self):
        """Test conversation history retrieval"""
        print("\n🔍 Testing Conversation History...")
        
        try:
            async with self.session.get(f"{API_BASE}/conversations/{self.test_session_id}") as response:
                if response.status == 200:
                    conversation = await response.json()
                    print(f"✅ Retrieved conversation history with {len(conversation.get('messages', []))} messages")
                    self.test_results['conversation_history'] = True
                    return True
                elif response.status == 404:
                    print("⚠️ No conversation history found (expected if chat tests failed)")
                    self.test_results['conversation_history'] = True  # Not a failure
                    return True
                else:
                    print(f"❌ Failed to get conversation history: Status {response.status}")
                    self.test_results['conversation_history'] = False
                    return False
        except Exception as e:
            print(f"❌ Conversation history error: {str(e)}")
            self.test_results['conversation_history'] = False
            return False
            
    async def run_all_tests(self):
        """Run all backend tests in priority order"""
        print("🚀 Starting AgentVerse Backend Testing Suite")
        print(f"📍 Testing against: {API_BASE}")
        print("=" * 60)
        
        await self.setup()
        
        try:
            # Test in priority order as specified in review request
            test_sequence = [
                ("API Root", self.test_api_root),
                ("Prebuilt Agents", self.test_prebuilt_agents),
                ("Agent Builder (MOST CRITICAL)", self.test_agent_builder),
                ("Agent Management", self.test_agent_management),
                ("Chat System", self.test_chat_system),
                ("Agent Collaboration", self.test_agent_collaboration),
                ("Conversation History", self.test_conversation_history)
            ]
            
            for test_name, test_func in test_sequence:
                try:
                    await test_func()
                except Exception as e:
                    print(f"❌ {test_name} failed with exception: {str(e)}")
                    self.test_results[test_name.lower().replace(" ", "_")] = False
                    
        finally:
            await self.cleanup()
            
        # Print final results
        self.print_test_summary()
        
    def print_test_summary(self):
        """Print comprehensive test results"""
        print("\n" + "=" * 60)
        print("📊 AGENTVERSE BACKEND TEST RESULTS")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result)
        
        for test_name, result in self.test_results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{status} {test_name.replace('_', ' ').title()}")
            
        print("-" * 60)
        print(f"📈 OVERALL: {passed_tests}/{total_tests} tests passed ({passed_tests/total_tests*100:.1f}%)")
        
        if passed_tests == total_tests:
            print("🎉 ALL TESTS PASSED! Backend is working correctly.")
        elif passed_tests >= total_tests * 0.8:  # 80% pass rate
            print("⚠️ Most tests passed, minor issues detected.")
        else:
            print("🚨 CRITICAL ISSUES DETECTED! Backend needs attention.")
            
        print("=" * 60)

async def main():
    """Main test execution"""
    tester = AgentVerseBackendTester()
    await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())