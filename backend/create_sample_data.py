"""
Sample Data Creation Script
Run this script to populate the database with sample data for testing
"""

from app.models.user import User
from app.models.team import Team, Channel, TeamMember
from app.models.task import Task
from app.models.message import Message
from app.utils.database import SessionLocal, engine, Base
from app.utils.security import get_password_hash
from datetime import datetime, timedelta

def create_sample_data():
    # Drop and recreate all tables (force fresh start)
    print("Creating database tables...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("✓ Tables created successfully")
    
    db = SessionLocal()
    
    try:
        print("Creating sample data...")
        
        # Create Users
        admin_user = User(
            email="admin@teamcollab.com",
            password_hash=get_password_hash("admin123"),
            name="Admin User",
            role="Admin",
            is_online=False
        )
        
        member1 = User(
            email="john@teamcollab.com",
            password_hash=get_password_hash("john123"),
            name="John Doe",
            role="Member",
            is_online=False
        )
        
        member2 = User(
            email="jane@teamcollab.com",
            password_hash=get_password_hash("jane123"),
            name="Jane Smith",
            role="Member",
            is_online=False
        )
        
        member3 = User(
            email="bob@teamcollab.com",
            password_hash=get_password_hash("bob123"),
            name="Bob Johnson",
            role="Member",
            is_online=False
        )
        
        db.add_all([admin_user, member1, member2, member3])
        db.commit()
        print("✓ Created 4 users")
        
        # Create Teams
        team1 = Team(
            name="Engineering Team",
            description="Software development and engineering",
            created_by_user_id=admin_user.id
        )
        
        team2 = Team(
            name="Marketing Team",
            description="Marketing and communications",
            created_by_user_id=admin_user.id
        )
        
        db.add_all([team1, team2])
        db.commit()
        print("✓ Created 2 teams")
        
        # Add Team Members
        team_members = [
            TeamMember(team_id=team1.id, user_id=admin_user.id, role="Admin"),
            TeamMember(team_id=team1.id, user_id=member1.id, role="Member"),
            TeamMember(team_id=team1.id, user_id=member2.id, role="Member"),
            TeamMember(team_id=team2.id, user_id=admin_user.id, role="Admin"),
            TeamMember(team_id=team2.id, user_id=member3.id, role="Member"),
        ]
        db.add_all(team_members)
        db.commit()
        print("✓ Added team members")
        
        # Create Channels
        channels = [
            Channel(team_id=team1.id, name="general", is_private=False),
            Channel(team_id=team1.id, name="development", is_private=False),
            Channel(team_id=team1.id, name="bugs", is_private=False),
            Channel(team_id=team1.id, name="admin-only", is_private=True),
            Channel(team_id=team2.id, name="general", is_private=False),
            Channel(team_id=team2.id, name="campaigns", is_private=False),
        ]
        db.add_all(channels)
        db.commit()
        print("✓ Created 6 channels")
        
        # Create Sample Messages
        general_channel = db.query(Channel).filter(
            Channel.team_id == team1.id,
            Channel.name == "general"
        ).first()
        
        messages = [
            Message(
                channel_id=general_channel.id,
                user_id=admin_user.id,
                content="Welcome to the Engineering Team! 👋",
                created_at=datetime.utcnow() - timedelta(hours=2)
            ),
            Message(
                channel_id=general_channel.id,
                user_id=member1.id,
                content="Thanks! Excited to be here!",
                created_at=datetime.utcnow() - timedelta(hours=1, minutes=30)
            ),
            Message(
                channel_id=general_channel.id,
                user_id=member2.id,
                content="Let's build something amazing together! 🚀",
                created_at=datetime.utcnow() - timedelta(hours=1)
            ),
        ]
        db.add_all(messages)
        db.commit()
        print("✓ Created sample messages")
        
        # Create Sample Tasks
        tasks = [
            Task(
                team_id=team1.id,
                title="Setup development environment",
                description="Install all required tools and dependencies",
                assigned_to_user_id=member1.id,
                created_by_user_id=admin_user.id,
                status="Done",
                priority="High",
                deadline=datetime.utcnow() - timedelta(days=1)
            ),
            Task(
                team_id=team1.id,
                title="Implement user authentication",
                description="Add JWT-based authentication to the API",
                assigned_to_user_id=member1.id,
                created_by_user_id=admin_user.id,
                status="In Progress",
                priority="High",
                deadline=datetime.utcnow() + timedelta(days=3)
            ),
            Task(
                team_id=team1.id,
                title="Design database schema",
                description="Create ERD and design database tables",
                assigned_to_user_id=member2.id,
                created_by_user_id=admin_user.id,
                status="Done",
                priority="High",
                deadline=datetime.utcnow() - timedelta(days=2)
            ),
            Task(
                team_id=team1.id,
                title="Write API documentation",
                description="Document all API endpoints with examples",
                assigned_to_user_id=member2.id,
                created_by_user_id=admin_user.id,
                status="To Do",
                priority="Medium",
                deadline=datetime.utcnow() + timedelta(days=7)
            ),
            Task(
                team_id=team1.id,
                title="Setup CI/CD pipeline",
                description="Configure automated testing and deployment",
                assigned_to_user_id=None,
                created_by_user_id=admin_user.id,
                status="To Do",
                priority="Low",
                deadline=datetime.utcnow() + timedelta(days=14)
            ),
            Task(
                team_id=team2.id,
                title="Plan Q4 marketing campaign",
                description="Create strategy for Q4 product launch",
                assigned_to_user_id=member3.id,
                created_by_user_id=admin_user.id,
                status="In Progress",
                priority="High",
                deadline=datetime.utcnow() + timedelta(days=5)
            ),
        ]
        db.add_all(tasks)
        db.commit()
        print("✓ Created 6 sample tasks")
        
        print("\n✅ Sample data created successfully!")
        print("\n📝 Test Accounts:")
        print("=" * 50)
        print("Admin Account:")
        print("  Email: admin@teamcollab.com")
        print("  Password: admin123")
        print("\nMember Accounts:")
        print("  Email: john@teamcollab.com | Password: john123")
        print("  Email: jane@teamcollab.com | Password: jane123")
        print("  Email: bob@teamcollab.com  | Password: bob123")
        print("=" * 50)
        
    except Exception as e:
        print(f"Error creating sample data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_data()
