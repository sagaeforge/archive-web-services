'use client';

import { useState, useEffect, ReactNode, useRef, useCallback, useMemo } from 'react';
import styles from './Calendar.module.css';

export type ViewType = 'month' | 'week';

interface CalendarProps {
    onDateSelect?: (date: Date) => void;
    viewType?: ViewType;
    onViewChange?: (view: ViewType) => void;
}

// 쓰로틀 함수 구현
function throttle<T extends (...args: any[]) => any>(
    func: T,
    limit: number
): (...args: Parameters<T>) => void {
    let inThrottle: boolean = false;
    return function (this: any, ...args: Parameters<T>) {
        if (!inThrottle) {
            func.apply(this, args);
            inThrottle = true;
            setTimeout(() => (inThrottle = false), limit);
        }
    };
}

export default function Calendar({ onDateSelect, viewType: externalViewType, onViewChange }: CalendarProps) {
    const [currentDate, setCurrentDate] = useState(new Date());
    const [selectedDate, setSelectedDate] = useState<Date | null>(new Date());
    const [viewType, setViewType] = useState<ViewType>(externalViewType || 'month');
    const [currentTime, setCurrentTime] = useState(new Date());

    // 무한 스크롤을 위한 월 배열 상태
    const [months, setMonths] = useState<Date[]>([]);
    const calendarBodyRef = useRef<HTMLDivElement>(null);
    const [visibleMonth, setVisibleMonth] = useState<Date>(new Date());
    const [totalMonthCount, setTotalMonthCount] = useState(25); // 초기 개수 (-12부터 +12까지)
    const [isLoading, setIsLoading] = useState(false);
    const MAX_MONTHS = 100; // 최대 월 수 제한

    // 초기 월 데이터 로드
    useEffect(() => {
        if (viewType === 'month') {
            // 현재 월을 포함하여 전후 12개월씩 로드
            const initialMonths = [];
            const seenMonths = new Set(); // 중복 월 방지용

            for (let i = -12; i <= 12; i++) {
                const date = new Date(currentDate);
                date.setMonth(currentDate.getMonth() + i);

                const monthKey = `${date.getFullYear()}-${date.getMonth()}`;
                if (!seenMonths.has(monthKey)) {
                    seenMonths.add(monthKey);
                    initialMonths.push(date);
                }
            }

            setMonths(initialMonths);
            setTotalMonthCount(initialMonths.length);
        }
    }, [viewType, currentDate]);

    // 월 스크롤 초기화를 위한 useEffect 추가
    useEffect(() => {
        // 컴포넌트 마운트 후 스크롤 초기화
        if (calendarBodyRef.current && viewType === 'month') {
            // 약간의 지연 후 스크롤 설정 (렌더링이 완료된 후)
            setTimeout(() => {
                if (calendarBodyRef.current) {
                    // 현재 월을 찾아 스크롤
                    const currentMonthElement = calendarBodyRef.current.querySelector(
                        `.${styles.firstDay}[data-date*="${visibleMonth.getFullYear()}-${visibleMonth.getMonth()}"]`
                    );

                    if (currentMonthElement) {
                        currentMonthElement.scrollIntoView({ behavior: 'auto', block: 'start' });
                    }
                }
            }, 100);
        }
    }, [viewType, visibleMonth]);

    // 현재 보이는 월 감지 - 스크롤 기반으로 최적화
    const detectVisibleMonth = useCallback(() => {
        if (!calendarBodyRef.current) return;

        // 컨테이너의 스크롤 위치 및 뷰포트 크기 가져오기
        const scrollTop = calendarBodyRef.current.scrollTop;
        const viewportHeight = calendarBodyRef.current.clientHeight;
        const viewportMiddle = scrollTop + (viewportHeight / 2);

        // 모든 월 표시기 가져오기 (1일마다 있음)
        const monthIndicators = Array.from(
            calendarBodyRef.current.querySelectorAll(`.${styles.monthIndicator}`)
        );

        if (monthIndicators.length === 0) return;

        // 뷰포트 중앙에 가장 가까운 월 표시기 찾기
        let closestIndicator: Element | null = null;
        let minDistance = Infinity;

        for (const indicator of monthIndicators) {
            const parent = indicator.parentElement;
            if (!parent) continue;

            const rect = parent.getBoundingClientRect();
            const distance = Math.abs(rect.top + window.scrollY - (scrollTop + viewportHeight / 3));

            if (distance < minDistance) {
                minDistance = distance;
                closestIndicator = indicator;
            }
        }

        if (closestIndicator) {
            // 월 문자열에서 년도와 월 추출
            const monthText = closestIndicator.textContent || '';
            const matches = monthText.match(/(\d{4})년\s+(\d{1,2})월/);

            if (matches && matches.length >= 3) {
                const year = parseInt(matches[1], 10);
                const month = parseInt(matches[2], 10) - 1; // JavaScript는 0-11 기반 월을 사용

                const newVisibleMonth = new Date(year, month, 1);

                // 현재 보이는 월이 바뀌었을 때만 상태 업데이트
                if (visibleMonth.getFullYear() !== newVisibleMonth.getFullYear() ||
                    visibleMonth.getMonth() !== newVisibleMonth.getMonth()) {
                    setVisibleMonth(newVisibleMonth);
                }
            }
        }
    }, [visibleMonth]);

    // 스크롤 이벤트 처리 - 최적화 버전
    useEffect(() => {
        // 초기 로드 시 현재 보이는 월 감지
        const initialDetectTimeout = setTimeout(detectVisibleMonth, 100);

        return () => {
            clearTimeout(initialDetectTimeout);
        };
    }, [viewType, detectVisibleMonth]);

    // 외부 viewType이 변경되면 내부 상태 업데이트
    useEffect(() => {
        if (externalViewType && externalViewType !== viewType) {
            setViewType(externalViewType);
        }
    }, [externalViewType, viewType]);

    // 현재 시간 갱신을 위한 타이머 설정
    useEffect(() => {
        const timer = setInterval(() => {
            setCurrentTime(new Date());
        }, 60000); // 1분마다 갱신

        return () => clearInterval(timer);
    }, []);

    // 추가 월 데이터 로딩 - 최적화 버전
    const loadMoreMonths = useCallback((direction: 'prev' | 'next', count: number) => {
        if (months.length === 0 || isLoading) return;

        setIsLoading(true);

        // 비동기로 처리하여 메인 스레드 차단 방지
        setTimeout(() => {
            const newMonths = [...months];
            const seenMonths = new Set(months.map(date => `${date.getFullYear()}-${date.getMonth()}`));

            const lastMonth = new Date(months[months.length - 1]);
            const firstMonth = new Date(months[0]);

            if (direction === 'next') {
                for (let i = 1; i <= count; i++) {
                    const nextMonth = new Date(lastMonth);
                    nextMonth.setMonth(lastMonth.getMonth() + i);

                    const monthKey = `${nextMonth.getFullYear()}-${nextMonth.getMonth()}`;
                    if (!seenMonths.has(monthKey)) {
                        seenMonths.add(monthKey);
                        newMonths.push(nextMonth);
                    }
                }
            } else {
                for (let i = 1; i <= count; i++) {
                    const prevMonth = new Date(firstMonth);
                    prevMonth.setMonth(firstMonth.getMonth() - i);

                    const monthKey = `${prevMonth.getFullYear()}-${prevMonth.getMonth()}`;
                    if (!seenMonths.has(monthKey)) {
                        seenMonths.add(monthKey);
                        newMonths.unshift(prevMonth);
                    }
                }
            }

            // 최대 월 수 제한으로 최적화
            let finalMonths = newMonths;
            if (newMonths.length > MAX_MONTHS) {
                // 너무 많은 월이 누적되면 가장 멀리 있는 월 제거
                if (direction === 'next') {
                    // 앞부분 잘라내기
                    finalMonths = newMonths.slice(newMonths.length - MAX_MONTHS);
                } else {
                    // 뒷부분 잘라내기
                    finalMonths = newMonths.slice(0, MAX_MONTHS);
                }
            }

            setMonths(finalMonths);
            setTotalMonthCount(finalMonths.length);
            setIsLoading(false);
        }, 0);
    }, [months, isLoading]);

    // 현재 달의 모든 일 구하기
    const getDaysInMonth = (year: number, month: number) => {
        return new Date(year, month + 1, 0).getDate();
    };

    // 월의 첫날의 요일 구하기 (0: 일요일, 6: 토요일)
    const getFirstDayOfMonth = (year: number, month: number) => {
        return new Date(year, month, 1).getDay();
    };

    // 전월로 이동
    const handlePrevMonth = useCallback(() => {
        const newDate = new Date(visibleMonth);
        newDate.setMonth(visibleMonth.getMonth() - 1);
        setVisibleMonth(newDate);
        setCurrentDate(newDate);

        // 월 뷰에서 해당 월로 스크롤
        if (viewType === 'month' && calendarBodyRef.current) {
            const monthElement = document.getElementById(`month-${newDate.getFullYear()}-${newDate.getMonth()}`);
            if (monthElement) {
                monthElement.scrollIntoView({ behavior: 'smooth' });
            }
        }
    }, [visibleMonth, viewType]);

    // 다음 월로 이동
    const handleNextMonth = useCallback(() => {
        const newDate = new Date(visibleMonth);
        newDate.setMonth(visibleMonth.getMonth() + 1);
        setVisibleMonth(newDate);
        setCurrentDate(newDate);

        // 월 뷰에서 해당 월로 스크롤
        if (viewType === 'month' && calendarBodyRef.current) {
            const monthElement = document.getElementById(`month-${newDate.getFullYear()}-${newDate.getMonth()}`);
            if (monthElement) {
                monthElement.scrollIntoView({ behavior: 'smooth' });
            }
        }
    }, [visibleMonth, viewType]);

    // 이전 주로 이동
    const handlePrevWeek = useCallback(() => {
        setCurrentDate(prev => {
            const newDate = new Date(prev);
            newDate.setDate(newDate.getDate() - 7);
            return newDate;
        });
    }, []);

    // 다음 주로 이동
    const handleNextWeek = useCallback(() => {
        setCurrentDate(prev => {
            const newDate = new Date(prev);
            newDate.setDate(newDate.getDate() + 7);
            return newDate;
        });
    }, []);

    // 오늘로 이동
    const handleToday = useCallback(() => {
        const today = new Date();
        setVisibleMonth(today);
        setCurrentDate(today);

        // 월 뷰에서 현재 월로 스크롤
        if (viewType === 'month' && calendarBodyRef.current) {
            const monthElement = document.getElementById(`month-${today.getFullYear()}-${today.getMonth()}`);
            if (monthElement) {
                monthElement.scrollIntoView({ behavior: 'smooth' });
            }
        }
    }, [viewType]);

    // 날짜 선택 핸들러
    const handleDateClick = useCallback((date: Date) => {
        setSelectedDate(date);
        setCurrentDate(date);
        setVisibleMonth(date);
        if (onDateSelect) {
            onDateSelect(date);
        }
    }, [onDateSelect]);

    // 탭 변경 핸들러
    const handleViewChange = useCallback((view: ViewType) => {
        setViewType(view);
        if (onViewChange) {
            onViewChange(view);
        }
    }, [onViewChange]);

    // 날짜 형식 변환 (2자리 숫자로)
    const formatNumber = (num: number): string => {
        return num < 10 ? `0${num}` : `${num}`;
    };

    // 현재 주의 시작일과 종료일 구하기
    const getWeekDates = useCallback((date: Date) => {
        const day = date.getDay();
        const diff = date.getDate() - day;

        const weekStart = new Date(date);
        weekStart.setDate(diff);

        const dates = [];
        for (let i = 0; i < 7; i++) {
            const nextDate = new Date(weekStart);
            nextDate.setDate(weekStart.getDate() + i);
            dates.push(nextDate);
        }

        return dates;
    }, []);

    // 특정 날짜가 오늘인지 확인
    const isToday = useCallback((date: Date) => {
        const today = new Date();
        return date.getDate() === today.getDate() &&
            date.getMonth() === today.getMonth() &&
            date.getFullYear() === today.getFullYear();
    }, []);

    // 현재 시간 위치를 픽셀로 계산
    const getCurrentTimePosition = useCallback(() => {
        const now = new Date();
        const hours = now.getHours();
        const minutes = now.getMinutes();
        return (hours * 40) + (minutes / 60 * 40);
    }, []);

    // 근무 시간인지 확인 (월-금, 9-18시)
    const isWorkHour = useCallback((date: Date, hour: number) => {
        const day = date.getDay();
        return day >= 1 && day <= 5 && hour >= 9 && hour < 18;
    }, []);

    // 월 단위 캘린더 렌더링 (무한 스크롤)
    const renderMonthView = useCallback(() => {
        // 중복된 월 제거 및 정렬
        const uniqueMonths = useMemo(() => {
            const monthMap = new Map<string, Date>();

            // 중복 제거 및 정렬을 위한 맵 생성
            months.forEach(date => {
                const key = `${date.getFullYear()}-${date.getMonth()}`;
                if (!monthMap.has(key)) {
                    monthMap.set(key, date);
                }
            });

            // 정렬된 배열로 변환
            return Array.from(monthMap.values()).sort((a, b) => {
                const yearDiff = a.getFullYear() - b.getFullYear();
                if (yearDiff !== 0) return yearDiff;
                return a.getMonth() - b.getMonth();
            });
        }, [months]);

        // 모든 월을 렌더링
        const visibleMonths = uniqueMonths;

        // 현재 중앙에 보이는 월 인덱스
        const visibleCenterMonthIndex = visibleMonths.findIndex(
            date => date.getFullYear() === visibleMonth.getFullYear() &&
                date.getMonth() === visibleMonth.getMonth()
        );

        // 연속적 캘린더 렌더링을 위한 최적화
        // 각 월의 날짜를 하나의 큰 배열로 렌더링
        const renderContinuousCalendar = () => {
            // 연속 캘린더 로직
            const allDays: ReactNode[] = [];
            const weekRows: ReactNode[] = [];
            let currentWeek: ReactNode[] = [];
            let currentWeekIndex = 0;

            // 모든 월의 모든 날짜를 하나의 배열에 채움
            visibleMonths.forEach((monthDate, monthIndex) => {
                const year = monthDate.getFullYear();
                const month = monthDate.getMonth();
                const daysInMonth = getDaysInMonth(year, month);
                const firstDayOfMonth = getFirstDayOfMonth(year, month);

                // 첫 월이 아니면 빈 날짜 추가 안 함 (연속성 유지)
                if (monthIndex === 0) {
                    // 첫 번째 월만 이전 달 날짜 채우기
                    for (let i = 0; i < firstDayOfMonth; i++) {
                        const prevMonth = new Date(year, month, 0);
                        const prevMonthLastDay = prevMonth.getDate();
                        const prevMonthDay = prevMonthLastDay - firstDayOfMonth + i + 1;

                        const prevMonthDate = new Date(year, month - 1, prevMonthDay);
                        const prevMonthYear = prevMonthDate.getFullYear();
                        const prevMonthMonth = prevMonthDate.getMonth();

                        allDays.push(
                            <div
                                key={`prev-${prevMonthYear}-${prevMonthMonth}-${prevMonthDay}`}
                                className={`${styles.calendarDay} ${styles.otherMonthDay}`}
                                onClick={() => handleDateClick(prevMonthDate)}
                                data-date={`${prevMonthYear}-${prevMonthMonth}-${prevMonthDay}`}
                            >
                                <span>{prevMonthDay}</span>
                            </div>
                        );
                    }
                }

                // 현재 달의 날짜 추가
                for (let d = 1; d <= daysInMonth; d++) {
                    const dayDate = new Date(year, month, d);
                    const isCurrentDay = isToday(dayDate);
                    const isFirstDay = d === 1; // 1일인지 확인
                    const dateKey = `${year}-${month}-${d}`;

                    const isSelected =
                        selectedDate &&
                        d === selectedDate.getDate() &&
                        month === selectedDate.getMonth() &&
                        year === selectedDate.getFullYear();

                    // 현재 달의 1일에만 월 표시
                    allDays.push(
                        <div
                            key={`day-${year}-${month}-${d}`}
                            data-date={dateKey}
                            className={`${styles.calendarDay} 
                                ${isCurrentDay ? styles.today : ''} 
                                ${isSelected ? styles.selected : ''}
                                ${isFirstDay ? styles.firstDay : ''}`
                            }
                            onClick={() => handleDateClick(new Date(year, month, d))}
                        >
                            {isFirstDay && (
                                <div className={styles.monthIndicator}>
                                    {dayDate.toLocaleString('ko-KR', { year: 'numeric', month: 'long' })}
                                </div>
                            )}
                            <span>{d}</span>
                        </div>
                    );
                }

                // 마지막 월만 다음 달 날짜 채우기
                if (monthIndex === visibleMonths.length - 1) {
                    const totalDays = allDays.length;
                    const remainingCells = 7 - (totalDays % 7);

                    if (remainingCells < 7) {
                        for (let i = 1; i <= remainingCells; i++) {
                            const nextMonthDate = new Date(year, month + 1, i);
                            const nextMonthYear = nextMonthDate.getFullYear();
                            const nextMonthMonth = nextMonthDate.getMonth();

                            allDays.push(
                                <div
                                    key={`next-${nextMonthYear}-${nextMonthMonth}-${i}`}
                                    className={`${styles.calendarDay} ${styles.otherMonthDay}`}
                                    onClick={() => handleDateClick(nextMonthDate)}
                                    data-date={`${nextMonthYear}-${nextMonthMonth}-${i}`}
                                >
                                    <span>{i}</span>
                                </div>
                            );
                        }
                    }
                }
            });

            // 주 단위로 그룹화
            for (let i = 0; i < allDays.length; i++) {
                currentWeek.push(allDays[i]);

                if (currentWeek.length === 7 || i === allDays.length - 1) {
                    // 7일이 채워지거나 마지막 날짜에 도달하면 주 추가
                    if (currentWeek.length > 0) {
                        // 마지막 주가 7일이 안 되면 빈 셀로 채움
                        while (currentWeek.length < 7) {
                            currentWeek.push(
                                <div key={`empty-${i}-${currentWeek.length}`} className={styles.calendarDay}>
                                    <span></span>
                                </div>
                            );
                        }

                        weekRows.push(
                            <div key={`week-continuous-${currentWeekIndex}`} className={styles.week}>
                                {currentWeek}
                            </div>
                        );
                        currentWeekIndex++;
                        currentWeek = [];
                    }
                }
            }

            return weekRows;
        };

        // 스크롤 이벤트 발생 시 자동으로 더 많은 월 로드 및 현재 보이는 월 감지
        const handleScroll = useCallback((e: React.UIEvent<HTMLDivElement>) => {
            if (isLoading) return;

            const { scrollTop, scrollHeight, clientHeight } = e.currentTarget;

            // 하단으로 스크롤 시 새 월 추가
            if (scrollTop + clientHeight >= scrollHeight - 500) {
                if (months.length < MAX_MONTHS) {
                    loadMoreMonths('next', 6);
                }
            }

            // 상단으로 스크롤 시 이전 월 추가
            if (scrollTop <= 500) {
                if (months.length < MAX_MONTHS) {
                    loadMoreMonths('prev', 6);
                }
            }

            // 현재 보이는 월 감지
            detectVisibleMonth();
        }, [isLoading, months.length, loadMoreMonths, detectVisibleMonth]);

        return (
            <div
                className={styles.calendarBody}
                ref={calendarBodyRef}
                onScroll={handleScroll}
            >
                <div className={styles.continuousCalendar}>
                    {renderContinuousCalendar()}
                </div>
            </div>
        );
    }, [months, isLoading, loadMoreMonths, detectVisibleMonth, visibleMonth, handleDateClick, isToday, selectedDate, getDaysInMonth, getFirstDayOfMonth]);

    // 주 단위 캘린더 렌더링 (메모이제이션)
    const renderWeekView = useCallback(() => {
        const weekDates = getWeekDates(currentDate);
        const currentTimePosition = getCurrentTimePosition();

        // 시간 레이블 생성
        const timeLabels = [];
        for (let hour = 0; hour < 24; hour++) {
            timeLabels.push(
                <div key={`time-${hour}`} className={styles.timeSlot}>
                    {formatNumber(hour)}:00
                </div>
            );
        }

        // 각 요일 열 생성
        const dayColumns = weekDates.map((date, index) => {
            const dayName = date.toLocaleDateString('ko-KR', { weekday: 'short' });
            const isCurrentDay = isToday(date);

            // 시간별 이벤트 슬롯 생성
            const eventSlots = [];
            for (let hour = 0; hour < 24; hour++) {
                const isWork = isWorkHour(date, hour);
                eventSlots.push(
                    <div
                        key={`event-${date.toISOString()}-${hour}`}
                        className={`${styles.eventSlot} ${isWork ? styles.workHourSlot : ''}`}
                    ></div>
                );
            }

            return (
                <div key={`day-${index}`} className={styles.dayColumn}>
                    <div className={styles.dayColumnHeader}>
                        <div className={styles.dayName}>{dayName}</div>
                        <div className={`${styles.dayDate} ${isCurrentDay ? styles.todayDate : ''}`}>
                            {date.getDate()}
                        </div>
                    </div>
                    {eventSlots}
                    {isCurrentDay && (
                        <div
                            className={styles.currentTimeIndicator}
                            style={{ top: `${currentTimePosition + 60}px` }}
                        >
                            <div className={styles.currentTimeIndicatorDot}></div>
                        </div>
                    )}
                </div>
            );
        });

        return (
            <div className={styles.weekViewContainer}>
                {/* 시간 열 */}
                <div className={styles.timeColumn}>
                    <div className={styles.dayColumnHeader}></div>
                    {timeLabels}
                </div>

                {/* 요일 열 */}
                {dayColumns}
            </div>
        );
    }, [currentDate, getWeekDates, getCurrentTimePosition, isToday, isWorkHour, formatNumber]);

    // 현재 월 이름 가져오기
    const getMonthName = useCallback((date: Date) => {
        return date.toLocaleString('ko-KR', { month: 'long' });
    }, []);

    // 현재 날짜 범위 표시 (월 또는 주)
    const getDateRangeDisplay = useCallback(() => {
        if (viewType === 'month') {
            return `${visibleMonth.getFullYear()}년 ${getMonthName(visibleMonth)}`;
        } else {
            const weekDates = getWeekDates(currentDate);
            const startDate = weekDates[0];
            const endDate = weekDates[6];

            // 같은 월인 경우
            if (startDate.getMonth() === endDate.getMonth()) {
                return `${startDate.getFullYear()}년 ${getMonthName(startDate)} ${startDate.getDate()}일 - ${endDate.getDate()}일`;
            }
            // 다른 월인 경우
            else {
                return `${startDate.getFullYear()}년 ${startDate.getMonth() + 1}월 ${startDate.getDate()}일 - ${endDate.getMonth() + 1}월 ${endDate.getDate()}일`;
            }
        }
    }, [viewType, visibleMonth, currentDate, getMonthName, getWeekDates]);

    // 요일 헤더 컴포넌트
    const DaysOfWeekHeader = () => {
        const daysOfWeek = ['일', '월', '화', '수', '목', '금', '토'];
        return (
            <div className={styles.daysOfWeek}>
                {daysOfWeek.map((day, index) => (
                    <div key={day} className={styles.dayOfWeek}>{day}</div>
                ))}
            </div>
        );
    };

    // 이전 버튼 핸들러
    const handlePrev = useCallback(() => {
        if (viewType === 'month') {
            handlePrevMonth();
        } else {
            handlePrevWeek();
        }
    }, [viewType, handlePrevMonth, handlePrevWeek]);

    // 다음 버튼 핸들러
    const handleNext = useCallback(() => {
        if (viewType === 'month') {
            handleNextMonth();
        } else {
            handleNextWeek();
        }
    }, [viewType, handleNextMonth, handleNextWeek]);

    return (
        <div className={`${styles.calendar} ${styles[viewType]}`}>
            {/* 요일 표시 헤더 */}
            <DaysOfWeekHeader />

            <div className={styles.calendarHeader}>
                <button onClick={handlePrev} className={styles.navButton}>
                    &lt;
                </button>
                <div className={styles.currentMonth}>
                    {getDateRangeDisplay()}
                </div>
                <button onClick={handleNext} className={styles.navButton}>
                    &gt;
                </button>
                <button onClick={handleToday} className={styles.todayButton}>
                    오늘
                </button>
            </div>

            {/* 뷰 타입에 따른 캘린더 본문 렌더링 */}
            {viewType === 'month' ? renderMonthView() : renderWeekView()}

            {/* 현재 시간 표시선 (주간 뷰만) */}
            {viewType === 'week' && (
                <div
                    className={styles.currentTimeIndicator}
                    style={{ top: `${getCurrentTimePosition()}px` }}
                >
                    <div className={styles.currentTimeDot}></div>
                    <div className={styles.currentTimeLine}></div>
                </div>
            )}
        </div>
    );
} 