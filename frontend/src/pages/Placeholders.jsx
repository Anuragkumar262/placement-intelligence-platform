import React from 'react';
import { PageHeader } from '../components/ui/PageHeader';
import { Card, CardContent } from '../components/ui/Card';
import { EmptyState } from '../components/ui/States';
import { Briefcase, UserCircle, FileText, CheckCircle2 } from 'lucide-react';

export const ProfilePlaceholder = () => (
  <div>
    <PageHeader title="Student Profile" description="Manage your academic details, skills, and resume." />
    <Card>
      <CardContent className="p-0">
        <EmptyState icon={UserCircle} title="Profile coming soon" description="You will be able to view and edit your profile here." />
      </CardContent>
    </Card>
  </div>
);

export const StudentJobsPlaceholder = () => (
  <div>
    <PageHeader title="Job Drives" description="Explore and apply for active campus placement drives." />
    <Card>
      <CardContent className="p-0">
        <EmptyState icon={Briefcase} title="Jobs coming soon" description="Active job drives will be listed here." />
      </CardContent>
    </Card>
  </div>
);

export const StudentTestsPlaceholder = () => (
  <div>
    <PageHeader title="Mock Tests" description="Take technical assessments to improve your placement readiness." />
    <Card>
      <CardContent className="p-0">
        <EmptyState icon={FileText} title="Tests coming soon" description="Mock tests tailored to your skills will appear here." />
      </CardContent>
    </Card>
  </div>
);

export const TnpJobsPlaceholder = () => (
  <div>
    <PageHeader title="Manage Job Drives" description="Create, edit, and monitor placement drives." />
    <Card>
      <CardContent className="p-0">
        <EmptyState icon={Briefcase} title="Job management coming soon" description="You will be able to manage job drives here." />
      </CardContent>
    </Card>
  </div>
);

export const TnpReadinessPlaceholder = () => (
  <div>
    <PageHeader title="Readiness Analytics" description="Monitor the overall placement readiness of the cohort." />
    <Card>
      <CardContent className="p-0">
        <EmptyState icon={CheckCircle2} title="Analytics coming soon" description="Cohort readiness metrics will be displayed here." />
      </CardContent>
    </Card>
  </div>
);
