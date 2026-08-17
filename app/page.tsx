'use client';

import { useState } from "react";
import styles from "./page.module.css";
import Calendar, { ViewType as CalendarViewType } from "./components/Calendar";

export default function Home() {
  const [activeView, setActiveView] = useState<CalendarViewType>('month');

  const handleViewChange = (view: CalendarViewType) => {
    setActiveView(view);
  };

  return (
    <div className={styles.container}>
      <aside className={styles.sidebar}>
        {/* 프로필 섹션 */}
        <div className={styles.profileSection}>
          <div className={styles.avatar}>JD</div>
          <div className={styles.profileInfo}>
            <div className={styles.profileName}>사용자</div>
            <div className={styles.profileEmail}>user@example.com</div>
          </div>
        </div>

        {/* 도구 섹션 */}
        <div>
          <h3 className={styles.sectionTitle}>도구</h3>
          <ul className={styles.sidebarList}>
            <li className={styles.sidebarItem}>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M12 6V12L16 14M22 12C22 17.5228 17.5228 22 12 22C6.47715 22 2 17.5228 2 12C2 6.47715 6.47715 2 12 2C17.5228 2 22 6.47715 22 12Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
              일정관리
            </li>
            <li className={styles.sidebarItem}>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M9 5H7C5.89543 5 5 5.89543 5 7V19C5 20.1046 5.89543 21 7 21H17C18.1046 21 19 20.1046 19 19V7C19 5.89543 18.1046 5 17 5H15M9 5C9 6.10457 9.89543 7 11 7H13C14.1046 7 15 6.10457 15 5M9 5C9 3.89543 9.89543 3 11 3H13C14.1046 3 15 3.89543 15 5M12 12H15M12 16H15M9 12H9.01M9 16H9.01" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
              </svg>
              태스크
            </li>
            <li className={styles.sidebarItem}>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M8 7V3M16 7V3M7 11H17M5 21H19C20.1046 21 21 20.1046 21 19V7C21 5.89543 20.1046 5 19 5H5C3.89543 5 3 5.89543 3 7V19C3 20.1046 3.89543 21 5 21Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
              일정보기
            </li>
          </ul>
        </div>

        {/* 캘린더 그룹 섹션 */}
        <div>
          <h3 className={styles.sectionTitle}>나의 캘린더</h3>
          <ul className={styles.sidebarList}>
            <li className={styles.calendarItem}>
              <span style={{ backgroundColor: '#4285F4' }}></span>
              기본
            </li>
            <li className={styles.calendarItem}>
              <span style={{ backgroundColor: '#EA4335' }}></span>
              업무
            </li>
            <li className={styles.calendarItem}>
              <span style={{ backgroundColor: '#34A853' }}></span>
              개인
            </li>
            <li className={styles.calendarItem}>
              <span style={{ backgroundColor: '#FBBC05' }}></span>
              가족
            </li>
          </ul>
        </div>

        {/* 공유 캘린더 섹션 */}
        <div>
          <h3 className={styles.sectionTitle}>공유 캘린더</h3>
          <ul className={styles.sidebarList}>
            <li className={styles.calendarItem}>
              <span style={{ backgroundColor: '#8E24AA' }}></span>
              팀 일정
            </li>
            <li className={styles.calendarItem}>
              <span style={{ backgroundColor: '#039BE5' }}></span>
              공휴일
            </li>
          </ul>
        </div>
      </aside>
      <main className={styles.mainContent}>
        <header className={styles.header}>
          <div className={styles.headerLeft}>
            <h1 className={styles.headerTitle}>캘린더</h1>

            <div className={styles.viewIcons}>
              <button
                className={`${styles.viewIcon} ${activeView === 'month' ? styles.active : ''}`}
                onClick={() => handleViewChange('month')}
                title="월 단위 보기"
              >
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <path d="M8 7V3M16 7V3M7 11H17M5 21H19C20.1046 21 21 20.1046 21 19V7C21 5.89543 20.1046 5 19 5H5C3.89543 5 3 5.89543 3 7V19C3 20.1046 3.89543 21 5 21Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              </button>
              <button
                className={`${styles.viewIcon} ${activeView === 'week' ? styles.active : ''}`}
                onClick={() => handleViewChange('week')}
                title="주 단위 보기"
              >
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <path d="M3 10H21M9 5V3M15 5V3M5 21H19C20.1046 21 21 20.1046 21 19V7C21 5.89543 20.1046 5 19 5H5C3.89543 5 3 5.89543 3 7V19C3 20.1046 3.89543 21 5 21ZM4 15H20M4 18H20" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
                </svg>
              </button>
            </div>
          </div>
        </header>
        <section className={styles.calendarContainer}>
          <Calendar
            viewType={activeView}
            onViewChange={(view) => setActiveView(view)}
          />
        </section>
      </main>
    </div>
  );
}
