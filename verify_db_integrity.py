#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Database Integrity Verification Script for TMS Nepal
Checks for orphaned records and data integrity issues.
"""
import sys
import io
from app import create_app, db
from models import User, ServiceProvider, AssistanceRequest, Review
from sqlalchemy import inspect

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def check_orphaned_service_providers():
    """Check for service providers with invalid user_id or approved_by"""
    print("\n=== Checking Service Providers ===")
    
    # Check for invalid user_id
    invalid_user_providers = db.session.query(ServiceProvider).filter(
        ~ServiceProvider.user_id.in_(db.session.query(User.id))
    ).all()
    
    if invalid_user_providers:
        print(f"[X] FOUND {len(invalid_user_providers)} providers with invalid user_id:")
        for p in invalid_user_providers:
            print(f"   - Provider ID {p.id} ({p.business_name}): user_id={p.user_id} does not exist")
    else:
        print("[OK] All service providers have valid user_id")
    
    # Check for invalid approved_by (excluding NULL which is valid)
    invalid_approver_providers = db.session.query(ServiceProvider).filter(
        ServiceProvider.approved_by.isnot(None),
        ~ServiceProvider.approved_by.in_(db.session.query(User.id))
    ).all()
    
    if invalid_approver_providers:
        print(f"[X] FOUND {len(invalid_approver_providers)} providers with invalid approved_by:")
        for p in invalid_approver_providers:
            print(f"   - Provider ID {p.id} ({p.business_name}): approved_by={p.approved_by} does not exist")
    else:
        print("[OK] All service providers have valid approved_by references")
    
    return len(invalid_user_providers) + len(invalid_approver_providers)


def check_orphaned_assistance_requests():
    """Check for assistance requests with invalid user_id or provider_id"""
    print("\n=== Checking Assistance Requests ===")
    
    # Check for invalid user_id
    invalid_user_requests = db.session.query(AssistanceRequest).filter(
        ~AssistanceRequest.user_id.in_(db.session.query(User.id))
    ).all()
    
    if invalid_user_requests:
        print(f"[X] FOUND {len(invalid_user_requests)} requests with invalid user_id:")
        for r in invalid_user_requests:
            print(f"   - Request ID {r.id} ({r.name}): user_id={r.user_id} does not exist")
    else:
        print("[OK] All assistance requests have valid user_id")
    
    # Check for invalid provider_id (excluding NULL which is valid)
    invalid_provider_requests = db.session.query(AssistanceRequest).filter(
        AssistanceRequest.provider_id.isnot(None),
        ~AssistanceRequest.provider_id.in_(db.session.query(ServiceProvider.id))
    ).all()
    
    if invalid_provider_requests:
        print(f"[X] FOUND {len(invalid_provider_requests)} requests with invalid provider_id:")
        for r in invalid_provider_requests:
            print(f"   - Request ID {r.id} ({r.name}): provider_id={r.provider_id} does not exist")
    else:
        print("[OK] All assistance requests have valid provider_id references")
    
    return len(invalid_user_requests) + len(invalid_provider_requests)


def check_orphaned_reviews():
    """Check for reviews with invalid provider_id or user_id"""
    print("\n=== Checking Reviews ===")
    
    # Check for invalid provider_id
    invalid_provider_reviews = db.session.query(Review).filter(
        ~Review.provider_id.in_(db.session.query(ServiceProvider.id))
    ).all()
    
    if invalid_provider_reviews:
        print(f"[X] FOUND {len(invalid_provider_reviews)} reviews with invalid provider_id:")
        for r in invalid_provider_reviews:
            print(f"   - Review ID {r.id}: provider_id={r.provider_id} does not exist")
    else:
        print("[OK] All reviews have valid provider_id")
    
    # Check for invalid user_id
    invalid_user_reviews = db.session.query(Review).filter(
        ~Review.user_id.in_(db.session.query(User.id))
    ).all()
    
    if invalid_user_reviews:
        print(f"[X] FOUND {len(invalid_user_reviews)} reviews with invalid user_id:")
        for r in invalid_user_reviews:
            print(f"   - Review ID {r.id}: user_id={r.user_id} does not exist")
    else:
        print("[OK] All reviews have valid user_id")
    
    return len(invalid_provider_reviews) + len(invalid_user_reviews)


def check_data_consistency():
    """Check for data consistency issues"""
    print("\n=== Checking Data Consistency ===")
    
    issues = 0
    
    # Check for accepted requests without provider_id
    accepted_no_provider = AssistanceRequest.query.filter(
        AssistanceRequest.status.in_(['accepted', 'in_progress', 'completed']),
        AssistanceRequest.provider_id.is_(None)
    ).all()
    
    if accepted_no_provider:
        print(f"[X] FOUND {len(accepted_no_provider)} accepted/in-progress/completed requests without provider:")
        for r in accepted_no_provider:
            print(f"   - Request ID {r.id} ({r.name}): status={r.status} but provider_id is NULL")
        issues += len(accepted_no_provider)
    else:
        print("[OK] All accepted/in-progress/completed requests have assigned providers")
    
    # Check for approved providers with NULL approved_by
    approved_no_approver = ServiceProvider.query.filter(
        ServiceProvider.approval_status == 'approved',
        ServiceProvider.approved_by.is_(None)
    ).all()
    
    if approved_no_approver:
        print(f"[!] FOUND {len(approved_no_approver)} approved providers without approver:")
        for p in approved_no_approver:
            print(f"   - Provider ID {p.id} ({p.business_name}): approved but approved_by is NULL")
        # This is a warning, not counted as critical issue
    else:
        print("[OK] All approved providers have approver information")
    
    return issues


def verify_database():
    """Main verification function"""
    app = create_app()
    
    with app.app_context():
        print("=" * 60)
        print("  TMS Nepal - Database Integrity Verification")
        print("=" * 60)
        
        total_issues = 0
        
        # Run all checks
        total_issues += check_orphaned_service_providers()
        total_issues += check_orphaned_assistance_requests()
        total_issues += check_orphaned_reviews()
        total_issues += check_data_consistency()
        
        print("\n" + "=" * 60)
        if total_issues == 0:
            print("[SUCCESS] DATABASE INTEGRITY CHECK PASSED")
            print("No orphaned records or integrity issues found!")
        else:
            print(f"[FAILED] DATABASE INTEGRITY CHECK FAILED")
            print(f"Found {total_issues} total integrity issues that need attention.")
            print("\nRecommendation: Fix these issues before applying model changes")
            print("or they may cause foreign key constraint violations.")
        print("=" * 60)
        
        return total_issues == 0


if __name__ == "__main__":
    success = verify_database()
    exit(0 if success else 1)

