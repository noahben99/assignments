    SELECT distinct customername
    FROM [silver].[vw_MyAssignmentsV2]


SELECT distinct customername
FROM [silver].[v_timesheet]
where submittedFor = 'V-STEVJACOBS'

CREATE TABLE wb.companies
(
    customer_id   INT IDENTITY(1,1) PRIMARY KEY,
    customer_name VARCHAR(255) NOT NULL
);

CREATE TABLE wb.customer_aliases
(
    customer_alias_id INT IDENTITY(1,1) PRIMARY KEY,
    customer_id       INT NOT NULL,
    alias_name        VARCHAR(255) NOT NULL,

    CONSTRAINT FK_customer_aliases_companies
        FOREIGN KEY (customer_id)
        REFERENCES wb.companies(customer_id)
);



CREATE OR ALTER PROCEDURE wb.company_create
    @customer_name varchar(255)
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO wb.companies
    (
        customer_name
    )
    OUTPUT
        inserted.customer_id,
        inserted.customer_name
    VALUES
    (
        @customer_name
    );
END;
GO

ALTER TABLE wb.companies
ADD CONSTRAINT UQ_companies_customer_name
UNIQUE (customer_name);
EXEC wb.company_create
    @customer_name = '
    Fidelity';



INSERT INTO wb.companies (customer_name)
VALUES
    ('Baylor University'),
    ('California Dept of Justice'),
    ('California Dept of Technology'),
    ('Cohen & Steers'),
    ('Columbia University'),
    ('Dallas College'),
    ('Delta Dental'),
    ('Los Angeles Dept of Public Health'),
   
    ('Georgia Lottery'),
    ('LA County Metro'),
    ('MWRA'),
    ('MasterCard'),
    ('McKinsey'),
    ('Nevada Dept of Transportation'),
    ('Orange County Sanitation'),
    ('Pyxus'),
    ('CalBar'),
    ('State of Maine'),
    ('Minnesota State Court'),
    ('Willis Towers Watson'),
    ('State Employees Credit Union'),
    ('Materion'),
    ('California Dept of Motor Vehicles'),
    ('State Of Vermont');

select * from wb.companies;


ALTER TABLE wb.customer_aliases
ADD CONSTRAINT UQ_customer_aliases_alias_name
UNIQUE (alias_name);


INSERT INTO wb.customer_aliases (customer_id, alias_name)
SELECT c.customer_id, v.alias_name
FROM (VALUES
    ('Baylor University', 'Baylor University'),
    ('California Dept of Justice', 'California Dept of Justice'),
    ('California Dept of Technology', 'CDT'),
    ('Cohen & Steers', 'Cohen & Steers'),
    ('Columbia University', 'Columbia University'),
    ('Dallas College', 'Dallas College'),
    ('Delta Dental', 'Delta Dental Plan Of Michigan, Inc.'),
    ('Los Angeles Dept of Public Health', 'DPH'),
    ('Fidelity', 'Fidelity Technology Group LLC'),
    ('Georgia Lottery', 'Georgia Technology Authority'),
    ('LA County Metro', 'Los Angeles County Metropolitan'),
    ('MWRA', 'MA Water Resources Authority'),
    ('MasterCard', 'MasterCard | Power BI EDE'),
    ('MasterCard', 'Mastercard Technologies LLC'),
    ('McKinsey', 'Mckinsey & Company, Inc. United States'),
    ('Nevada Dept of Transportation', 'Nevada Department Of Transportation'),
    ('Orange County Sanitation', 'OCSan'),
    ('Pyxus', 'Pyxus Holdings, Inc'),
    ('CalBar', 'State Bar of California'),
    ('State of Maine', 'State of Maine Office of'),
    ('Minnesota State Court', 'State of Minnesota State Court'),
    ('Willis Towers Watson', 'Willis Towers Watson US LLC'),
    ('State Employees Credit Union', 'SECU'),
    ('Materion', 'Materion'),
    ('California Dept of Motor Vehicles', 'CA DMV'),
    ('California Dept of Technology', 'CA Dept of Technology'),
    ('Cohen & Steers', 'Cohen & Steers, Inc.'),
    ('State Of Vermont', 'State Of Vermont'),
    ('Dell Marketing L.P.','MWRA')
) v(customer_name, alias_name)
JOIN wb.companies c
    ON c.customer_name = v.customer_name;



    SELECT
    c.customer_id,
    c.customer_name,
    a.alias_name
FROM wb.companies AS c
LEFT JOIN wb.customer_aliases AS a
    ON a.customer_id = c.customer_id
ORDER BY
    c.customer_name,
    a.alias_name;


CREATE TABLE wb.tasks
(
    task_id INT IDENTITY(1,1) NOT NULL,
    customer_id INT NOT NULL,

    task_title VARCHAR(100) NOT NULL,

    task_status VARCHAR(20) NOT NULL
        CONSTRAINT DF_tasks_task_status
        DEFAULT ('Not Started'),

    dataverse_task_name VARCHAR(255) NULL,

    sequence INT NOT NULL
        CONSTRAINT DF_tasks_sequence
        DEFAULT (100),

    show_on_dashboard BIT NOT NULL
        CONSTRAINT DF_tasks_show_on_dashboard
        DEFAULT (1),

    CONSTRAINT PK_tasks
        PRIMARY KEY (task_id),

    CONSTRAINT FK_tasks_companies
        FOREIGN KEY (customer_id)
        REFERENCES wb.companies(customer_id),

    CONSTRAINT CK_tasks_task_status
        CHECK (task_status IN (
            'Not Started',
            'In Progress',
            'Complete',
            'N/A'
        )),

    CONSTRAINT CK_tasks_sequence
        CHECK (sequence >= 0)
);
GO


CREATE TABLE wb.task_activities
(
    task_activity_id INT IDENTITY(1,1) NOT NULL,
    task_id INT NOT NULL,

    activity_date DATE NOT NULL
        CONSTRAINT DF_task_activities_activity_date
        DEFAULT (CONVERT(date, GETDATE())),

    hours DECIMAL(5,2) NOT NULL,

    note VARCHAR(1000) NULL,

    CONSTRAINT PK_task_activities
        PRIMARY KEY (task_activity_id),

    CONSTRAINT FK_task_activities_tasks
        FOREIGN KEY (task_id)
        REFERENCES wb.tasks(task_id),

    CONSTRAINT CK_task_activities_hours
        CHECK (hours > 0)
);
GO    ALTER TABLE wb.tasks
DROP CONSTRAINT DF_tasks_show_on_dashboard;
GO

ALTER TABLE wb.tasks
ADD CONSTRAINT DF_tasks_show_on_dashboard
DEFAULT (0) FOR show_on_dashboard;
GO


select * from wb.tasks;

ALTER TABLE wb.tasks
ADD phase VARCHAR(50) NOT NULL
    CONSTRAINT DF_tasks_phase
    DEFAULT ('10 Pursuit');
GO

ALTER TABLE wb.tasks
ADD CONSTRAINT CK_tasks_phase
CHECK (phase IN (
    '10 Pursuit',
    '20 Pre-Engagement',
    '30 Research + Delivery',
    '40 Closeout'
));
GO

ALTER TABLE wb.tasks
DROP CONSTRAINT CK_tasks_phase;
GO

ALTER TABLE wb.tasks
DROP COLUMN phase;
GO

ALTER TABLE wb.tasks
DROP CONSTRAINT CK_tasks_sequence;
GO

ALTER TABLE wb.tasks
ADD CONSTRAINT CK_tasks_sequence
CHECK (sequence BETWEEN 1000 AND 4999);
GO


ALTER TABLE wb.tasks
DROP COLUMN dataverse_task_name;
GO


ALTER TABLE wb.tasks
ADD CONSTRAINT UQ_tasks_customer_task
UNIQUE (customer_id, task_title);
GO


CREATE OR ALTER PROCEDURE wb.task_initialization
    @customer_id INT
AS
BEGIN
    SET NOCOUNT ON;

    -- Validate customer
    IF NOT EXISTS
    (
        SELECT 1
        FROM wb.companies
        WHERE customer_id = @customer_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT(
                'Customer ID ',
                @customer_id,
                ' was not found. No tasks were created.'
            ) AS message,
            0 AS tasks_created;

        RETURN;
    END;


    -- Standard initialization tasks
    DECLARE @initial_tasks TABLE
    (
        sequence   INT NOT NULL,
        task_title VARCHAR(100) NOT NULL
    );

    INSERT INTO @initial_tasks
    (
        sequence,
        task_title
    )
    VALUES
        (1000, 'my first pursuit task'),
        (2000, 'my first pre-engagement task'),
        (3000, 'my first research and delivery task'),
        (4000, 'my first closeout task');


    -- Add only tasks the customer does not already have
    INSERT INTO wb.tasks
    (
        customer_id,
        task_title,
        sequence
    )
    SELECT
        @customer_id,
        i.task_title,
        i.sequence
    FROM @initial_tasks AS i
    WHERE NOT EXISTS
    (
        SELECT 1
        FROM wb.tasks AS t
        WHERE t.customer_id = @customer_id
          AND t.task_title = i.task_title
    );


    DECLARE @tasks_created INT = @@ROWCOUNT;


    -- App-friendly result
    SELECT
        CAST(1 AS BIT) AS success,
        CONCAT(
            @tasks_created,
            ' missing initialization task(s) added.'
        ) AS message,
        @tasks_created AS tasks_created;
END;
GO


EXEC wb.task_initialization @customer_id = 1;




CREATE OR ALTER PROCEDURE wb.task_add
    @customer_id INT,
    @sequence INT,
    @task_title VARCHAR(100)
AS
BEGIN
    SET NOCOUNT ON;

    -- Validate customer
    IF NOT EXISTS (
        SELECT 1
        FROM wb.companies
        WHERE customer_id = @customer_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT(
                'Customer ID ', @customer_id,
                ' was not found. Task was not created.'
            ) AS message,
            CAST(NULL AS INT) AS task_id;

        RETURN;
    END;

    -- Validate sequence
    IF @sequence NOT BETWEEN 1000 AND 4999
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Sequence must be between 1000 and 4999.' AS message,
            CAST(NULL AS INT) AS task_id;

        RETURN;
    END;

    -- Validate title
    IF NULLIF(LTRIM(RTRIM(@task_title)), '') IS NULL
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Task title cannot be blank.' AS message,
            CAST(NULL AS INT) AS task_id;

        RETURN;
    END;

    -- Prevent duplicate task for this customer
    IF EXISTS (
        SELECT 1
        FROM wb.tasks
        WHERE customer_id = @customer_id
          AND task_title = @task_title
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT(
                'Task "', @task_title,
                '" already exists for this customer.'
            ) AS message,
            CAST(NULL AS INT) AS task_id;

        RETURN;
    END;

    -- Add task
    INSERT INTO wb.tasks (
        customer_id,
        sequence,
        task_title
    )
    VALUES (
        @customer_id,
        @sequence,
        LTRIM(RTRIM(@task_title))
    );

    DECLARE @task_id INT = SCOPE_IDENTITY();

    SELECT
        CAST(1 AS BIT) AS success,
        CONCAT('Task "', @task_title, '" created.') AS message,
        @task_id AS task_id;
END;
GO



EXEC wb.task_add
    @customer_id
     = 1,
    @sequence = 3150,
    @task_title = 'Review customer files';

select * from wb.tasks where customer_id = 1;



CREATE OR ALTER PROCEDURE wb.task_update_status
    @task_id INT,
    @task_status VARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;

    -- Validate task
    IF NOT EXISTS (
        SELECT 1
        FROM wb.tasks
        WHERE task_id = @task_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT('Task ID ', @task_id, ' was not found. Status was not updated.') AS message;

        RETURN;
    END;

    -- Validate status
    IF @task_status NOT IN (
        'Not Started',
        'In Progress',
        'Complete'
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT(
                'Invalid task status: "',
                @task_status,
                '". Valid values are Not Started, In Progress, or Complete.'
            ) AS message;

        RETURN;
    END;

    -- Update task
    UPDATE wb.tasks
    SET task_status = @task_status
    WHERE task_id = @task_id;

    -- App-friendly response
    SELECT
        CAST(1 AS BIT) AS success,
        CONCAT(
            'Task ID ',
            @task_id,
            ' updated to "',
            @task_status,
            '".'
        ) AS message;
END;
GO



EXEC wb.task_update_status
    @task_id = 1,
    
    @task_status = 'In Progress';

drop procedure wb.task_update_status;



CREATE OR ALTER PROCEDURE wb.task_update
    @task_id            INT,
    @task_title         VARCHAR(100),
    @task_status        VARCHAR(20),
    @sequence           INT,
    @show_on_dashboard  BIT
AS
BEGIN
    SET NOCOUNT ON;

    -- Validate task
    IF NOT EXISTS (
        SELECT 1
        FROM wb.tasks
        WHERE task_id = @task_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT('Task ID ', @task_id, ' was not found. No changes were made.') AS message;
        RETURN;
    END;

    -- Validate title
    IF NULLIF(LTRIM(RTRIM(@task_title)), '') IS NULL
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Task title cannot be blank.' AS message;
        RETURN;
    END;

    -- Validate status
    IF @task_status NOT IN (
        'Not Started',
        'In Progress',
        'Complete'
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT(
                'Invalid task status: ',
                @task_status,
                '. Valid values are Not Started, In Progress, or Complete.'
            ) AS message;
        RETURN;
    END;

    -- Validate sequence / phase
    IF @sequence NOT BETWEEN 1000 AND 4999
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Sequence must be between 1000 and 4999.' AS message;
        RETURN;
    END;

    -- Prevent duplicate task title for this customer
    IF EXISTS (
        SELECT 1
        FROM wb.tasks current_task
        INNER JOIN wb.tasks other_task
            ON other_task.customer_id = current_task.customer_id
        WHERE current_task.task_id = @task_id
          AND other_task.task_title = LTRIM(RTRIM(@task_title))
          AND other_task.task_id <> @task_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Another task with this title already exists for this customer.' AS message;
        RETURN;
    END;

    -- Update task
    UPDATE wb.tasks
    SET
        task_title        = LTRIM(RTRIM(@task_title)),
        task_status       = @task_status,
        sequence          = @sequence,
        show_on_dashboard = @show_on_dashboard
    WHERE task_id = @task_id;

    -- App-friendly response
    SELECT
        CAST(1 AS BIT) AS success,
        CONCAT('Task ID ', @task_id, ' updated.') AS message;
END;
GO




EXEC wb.task_update
    @task_id = 1,
    
    @task_title = 'Review customer files',
    @task_status = 'In Progress',
    @sequence = 3150,
    @show_on_dashboard = 1;


ALTER TABLE wb.tasks
DROP CONSTRAINT UQ_tasks_customer_task;
GO    


CREATE OR ALTER PROCEDURE wb.task_update
    @task_id INT,
    @task_title VARCHAR(100),
    @task_status VARCHAR(20),
    @sequence INT,
    @show_on_dashboard BIT
AS
BEGIN
    SET NOCOUNT ON;

    -- Validate task
    IF NOT EXISTS (
        SELECT 1
        FROM wb.tasks
        WHERE task_id = @task_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT('Task ID ', @task_id, ' not found. No changes made.') AS message;
        RETURN;
    END;

    -- Validate title
    IF NULLIF(LTRIM(RTRIM(@task_title)), '') IS NULL
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Task title cannot be blank.' AS message;
        RETURN;
    END;

    -- Validate status
    IF @task_status NOT IN ('Not Started', 'In Progress', 'Complete')
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT(
                'Invalid task status: ',
                @task_status,
                '. Valid values are Not Started, In Progress, or Complete.'
            ) AS message;
        RETURN;
    END;

    -- Validate sequence
    IF @sequence NOT BETWEEN 1000 AND 4999
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Sequence must be between 1000 and 4999.' AS message;
        RETURN;
    END;

    UPDATE wb.tasks
    SET
        task_title = LTRIM(RTRIM(@task_title)),
        task_status = @task_status,
        sequence = @sequence,
        show_on_dashboard = @show_on_dashboard
    WHERE task_id = @task_id;

    SELECT
        CAST(1 AS BIT) AS success,
        CONCAT('Task ID ', @task_id, ' updated.') AS message;
END;
GO


SELECT * FROM wb.tasks where task_id = 1;


CREATE OR ALTER PROCEDURE wb.get_tasks_by_customer
    @customer_id INT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        task_id,
        task_title,
        task_status,
        sequence,
        CASE
            WHEN sequence BETWEEN 1000 AND 1999 THEN '10 Pursuit'
            WHEN sequence BETWEEN 2000 AND 2999 THEN '20 Pre-Engagement'
            WHEN sequence BETWEEN 3000 AND 3999 THEN '30 Research + Delivery'
            WHEN sequence BETWEEN 4000 AND 4999 THEN '40 Closeout'
        END AS phase,
        show_on_dashboard
    FROM wb.tasks
    WHERE customer_id = @customer_id
    ORDER BY sequence, task_id;
END;
GO



EXEC wb.get_tasks_by_customer
    @customer_id = 1;
    


CREATE OR ALTER PROCEDURE wb.get_dashboard_tasks
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        c.customer_name,
        t.task_title,
        t.task_status,

        CASE
            WHEN t.sequence BETWEEN 1000 AND 1999 THEN '10 Pursuit'
            WHEN t.sequence BETWEEN 2000 AND 2999 THEN '20 Pre-Engagement'
            WHEN t.sequence BETWEEN 3000 AND 3999 THEN '30 Research + Delivery'
            WHEN t.sequence BETWEEN 4000 AND 4999 THEN '40 Closeout'
        END AS phase,

        t.customer_id,
        t.task_id

    FROM wb.tasks AS t
    INNER JOIN wb.companies AS c
        ON c.customer_id = t.customer_id

    WHERE
        t.show_on_dashboard = 1
        AND t.task_status NOT IN ('Complete', 'N/A')

    ORDER BY
        t.sequence,
        c.customer_name,
        t.task_id;
END;
GO    


EXEC wb.get_dashboard_tasks;



select * from wb.task_activities



            CREATE OR ALTER PROCEDURE wb.task_activity_create
                @task_id       INT,
                @activity_date DATE,
                @hours         DECIMAL(5,2),
                @note          VARCHAR(1000)
            AS
            BEGIN
                SET NOCOUNT ON;

                -- Validate task
                IF NOT EXISTS (
                    SELECT 1
                    FROM wb.tasks
                    WHERE task_id = @task_id
                )
                BEGIN
                    SELECT
                        CAST(0 AS BIT) AS success,
                        CONCAT('Task ID ', @task_id, ' not found. Activity not created.') AS message,
                        CAST(NULL AS INT) AS task_activity_id;
                    RETURN;
                END;

                -- Validate activity date
                IF @activity_date IS NULL
                BEGIN
                    SELECT
                        CAST(0 AS BIT) AS success,
                        'Activity date is required.' AS message,
                        CAST(NULL AS INT) AS task_activity_id;
                    RETURN;
                END;

                -- Validate hours
                IF @hours IS NULL OR @hours <= 0
                BEGIN
                    SELECT
                        CAST(0 AS BIT) AS success,
                        'Hours must be greater than zero.' AS message,
                        CAST(NULL AS INT) AS task_activity_id;
                    RETURN;
                END;

                -- Create activity
                INSERT INTO wb.task_activities (
                    task_id,
                    activity_date,
                    hours,
                    note
                )
                VALUES (
                    @task_id,
                    @activity_date,
                    @hours,
                    NULLIF(LTRIM(RTRIM(@note)), '')
                );

                DECLARE @task_activity_id INT =
                    CONVERT(INT, SCOPE_IDENTITY());

                SELECT
                    CAST(1 AS BIT) AS success,
                    CONCAT('Activity created for Task ID ', @task_id, '.') AS message,
                    @task_activity_id AS task_activity_id;
            END;
            GO


EXEC wb.create_task_activity
    @task_id = 1,
    
    @activity_date = '2026-09-07',
    @hours = 1.25,
    @note = 'Reviewed customer files and prepared follow-up.';

drop procedure if exists wb.update_task_activity;
drop procedure if exists wb.create_task_activity;
drop procedure if exists wb.delete_task_activity;

CREATE OR ALTER PROCEDURE wb.task_activity_update
    @task_activity_id INT,
    @activity_date DATE,
    @hours DECIMAL(5,2),
    @note VARCHAR(1000)
AS
BEGIN
    SET NOCOUNT ON;

    -- Validate activity
    IF NOT EXISTS (
        SELECT 1
        FROM wb.task_activities
        WHERE task_activity_id = @task_activity_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT(
                'Task activity ID ',
                @task_activity_id,
                ' not found. No changes made.'
            ) AS message;

        RETURN;
    END;

    -- Validate activity date
    IF @activity_date IS NULL
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Activity date is required.' AS message;

        RETURN;
    END;

    -- Validate hours
    IF @hours <= 0
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Hours must be greater than zero.' AS message;

        RETURN;
    END;

    -- Update activity
    UPDATE wb.task_activities
    SET
        activity_date = @activity_date,
        hours = @hours,
        note = NULLIF(LTRIM(RTRIM(@note)), '')
    WHERE task_activity_id = @task_activity_id;

    -- App-friendly response
    SELECT
        CAST(1 AS BIT) AS success,
        CONCAT(
            'Task activity ID ',
            @task_activity_id,
            ' updated.'
        ) AS message;
END;
GO    


EXEC wb.task_activity_update
    @task_activity_id = 1,
    
    @activity_date = '2026-09-07',
    @hours = 1.50,
    @note = 'Updated activity notes.';

EXEC wb.create_task_activity
    @task_id = 7,
    
    @activity_date = '2026-09-08',
    @hours = 3.25,
    @note = 'more stuff to review.';    

EXEC wb.task_initialization @customer_id = 12;    


exec [wb].[get_tasks_by_customer] 12;



select * from wb.companies



CREATE OR ALTER PROCEDURE wb.get_task_activities_by_customer
    @customer_id INT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        a.task_activity_id,
        a.task_id,
        a.activity_date,
        a.hours,
        a.note
    FROM wb.task_activities AS a
    INNER JOIN wb.tasks AS t
        ON t.task_id = a.task_id
    WHERE t.customer_id = @customer_id
    ORDER BY
        a.activity_date DESC,
        a.task_activity_id DESC;
END;
GO
EXEC wb.get_task_activities_by_customer @customer_id = 12;




CREATE OR ALTER PROCEDURE wb.task_activity_delete
    @task_activity_id INT
AS
BEGIN
    SET NOCOUNT ON;

    -- Validate activity exists
    IF NOT EXISTS (
        SELECT 1
        FROM wb.task_activities
        WHERE task_activity_id = @task_activity_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT(
                'Task activity ID ',
                @task_activity_id,
                ' was not found. Nothing was deleted.'
            ) AS message;

        RETURN;
    END;

    -- Delete activity
    DELETE FROM wb.task_activities
    WHERE task_activity_id = @task_activity_id;

    -- App-friendly response
    SELECT
        CAST(1 AS BIT) AS success,
        CONCAT(
            'Task activity ID ',
            @task_activity_id,
            ' deleted.'
        ) AS message;
END;
GO
EXEC wb.task_activity_delete @task_activity_id = 1;



wb.company_create

wb.task_initialization
wb.task_add
wb.task_update

wb.get_tasks_by_customer
wb.get_dashboard_tasks;


wb.update_task_activity >> task_activity_update
wb.create_task_activity >> task_activity_create
wb.delete_task_activity >> task_activity_delete
wb.get_task_activities_by_customer


CREATE OR ALTER PROCEDURE wb.company_update
    @customer_id   INT,
    @customer_name VARCHAR(255)
AS
BEGIN
    SET NOCOUNT ON;

    -- Validate customer exists
    IF NOT EXISTS (
        SELECT 1
        FROM wb.companies
        WHERE customer_id = @customer_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT(
                'Customer ID ',
                @customer_id,
                ' not found. No changes made.'
            ) AS message;

        RETURN;
    END;

    -- Validate customer name
    IF NULLIF(LTRIM(RTRIM(@customer_name)), '') IS NULL
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Customer name cannot be blank.' AS message;

        RETURN;
    END;

    -- Update company
    UPDATE wb.companies
    SET customer_name = LTRIM(RTRIM(@customer_name))
    WHERE customer_id = @customer_id;

    -- App-friendly response
    SELECT
        CAST(1 AS BIT) AS success,
        CONCAT(
            'Customer ID ',
            @customer_id,
            ' updated to "',
            LTRIM(RTRIM(@customer_name)),
            '".'
        ) AS message;
END;
GO


EXEC wb.company_update

@customer_id = 1,

@customer_name = 'Fidelity';



CREATE OR ALTER PROCEDURE wb.customer_alias_create
    @customer_id INT,
    @customer_alias VARCHAR(255)
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS (
        SELECT 1
        FROM wb.companies
        WHERE customer_id = @customer_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT('Customer ID ', @customer_id, ' not found. Alias not created.') AS message,
            CAST(NULL AS INT) AS customer_alias_id;
        RETURN;
    END;

    IF NULLIF(LTRIM(RTRIM(@customer_alias)), '') IS NULL
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Customer alias cannot be blank.' AS message,
            CAST(NULL AS INT) AS customer_alias_id;
        RETURN;
    END;

    INSERT INTO wb.customer_aliases (
        customer_id,
        alias_name
    )
    VALUES (
        @customer_id,
        LTRIM(RTRIM(@customer_alias))
    );

    DECLARE @customer_alias_id INT = CONVERT(INT, SCOPE_IDENTITY());

    SELECT
        CAST(1 AS BIT) AS success,
        'Customer alias created.' AS message,
        @customer_alias_id AS customer_alias_id;
END;
GO



CREATE OR ALTER PROCEDURE wb.customer_alias_update
    @customer_alias_id INT,
    @customer_alias VARCHAR(255)
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS (
        SELECT 1
        FROM wb.customer_aliases
        WHERE customer_alias_id = @customer_alias_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT('Customer alias ID ', @customer_alias_id, ' not found. No changes made.') AS message;
        RETURN;
    END;

    IF NULLIF(LTRIM(RTRIM(@customer_alias)), '') IS NULL
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Customer alias cannot be blank.' AS message;
        RETURN;
    END;

    UPDATE wb.customer_aliases
    SET alias_name = LTRIM(RTRIM(@customer_alias))
    WHERE customer_alias_id = @customer_alias_id;

    SELECT
        CAST(1 AS BIT) AS success,
        CONCAT('Customer alias ID ', @customer_alias_id, ' updated.') AS message;
END;
GO


CREATE OR ALTER PROCEDURE wb.customer_alias_delete
    @customer_alias_id INT
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS (
        SELECT 1
        FROM wb.customer_aliases
        WHERE customer_alias_id = @customer_alias_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT('Customer alias ID ', @customer_alias_id, ' not found. Nothing deleted.') AS message;
        RETURN;
    END;

    DELETE FROM wb.customer_aliases
    WHERE customer_alias_id = @customer_alias_id;

    SELECT
        CAST(1 AS BIT) AS success,
        CONCAT('Customer alias ID ', @customer_alias_id, ' deleted.') AS message;
END;
GO



CREATE OR ALTER PROCEDURE wb.get_customer_aliases
    @customer_id INT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        customer_alias_id,
        customer_id,
        alias_name
    FROM wb.customer_aliases
    WHERE customer_id = @customer_id
    ORDER BY alias_name;
END;
GO


EXEC wb.get_customer_aliases
    @customer_id = 15;



CREATE TABLE wb.customer_contacts
(
    customer_contact_id INT IDENTITY(1,1) NOT NULL,
    customer_id         INT NOT NULL,
    full_name           VARCHAR(255) NOT NULL,
    role                VARCHAR(255) NULL,
    email               VARCHAR(255) NULL,
    msft_alias          VARCHAR(100) NULL,

    CONSTRAINT PK_customer_contacts
        PRIMARY KEY (customer_contact_id),

    CONSTRAINT FK_customer_contacts_companies
        FOREIGN KEY (customer_id)
        REFERENCES wb.companies(customer_id)
);
GO    

CREATE OR ALTER PROCEDURE wb.customer_contact_create
    @customer_id INT,
    @full_name VARCHAR(255),
    @role VARCHAR(255) = NULL,
    @email VARCHAR(255) = NULL,
    @msft_alias VARCHAR(100) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS
    (
        SELECT 1
        FROM wb.companies
        WHERE customer_id = @customer_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT('Customer ID ', @customer_id,
                   ' not found. Contact not created.') AS message,
            CAST(NULL AS INT) AS customer_contact_id;
        RETURN;
    END;

    IF NULLIF(LTRIM(RTRIM(@full_name)), '') IS NULL
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Contact name cannot be blank.' AS message,
            CAST(NULL AS INT) AS customer_contact_id;
        RETURN;
    END;

    INSERT INTO wb.customer_contacts
    (
        customer_id,
        full_name,
        role,
        email,
        msft_alias
    )
    VALUES
    (
        @customer_id,
        LTRIM(RTRIM(@full_name)),
        NULLIF(LTRIM(RTRIM(@role)), ''),
        NULLIF(LTRIM(RTRIM(@email)), ''),
        NULLIF(LTRIM(RTRIM(@msft_alias)), '')
    );

    DECLARE @customer_contact_id INT =
        CONVERT(INT, SCOPE_IDENTITY());

    SELECT
        CAST(1 AS BIT) AS success,
        'Contact created.' AS message,
        @customer_contact_id AS customer_contact_id;
END;
GO


CREATE OR ALTER PROCEDURE wb.customer_contact_update
    @customer_contact_id INT,
    @customer_id INT,
    @full_name VARCHAR(255),
    @role VARCHAR(255) = NULL,
    @email VARCHAR(255) = NULL,
    @msft_alias VARCHAR(100) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS
    (
        SELECT 1
        FROM wb.customer_contacts
        WHERE customer_contact_id = @customer_contact_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT('Contact ID ', @customer_contact_id,
                   ' not found. No changes made.') AS message;
        RETURN;
    END;

    IF NOT EXISTS
    (
        SELECT 1
        FROM wb.companies
        WHERE customer_id = @customer_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT('Customer ID ', @customer_id,
                   ' not found. No changes made.') AS message;
        RETURN;
    END;

    IF NULLIF(LTRIM(RTRIM(@full_name)), '') IS NULL
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Contact name cannot be blank.' AS message;
        RETURN;
    END;

    UPDATE wb.customer_contacts
    SET
        customer_id = @customer_id,
        full_name = LTRIM(RTRIM(@full_name)),
        role = NULLIF(LTRIM(RTRIM(@role)), ''),
        email = NULLIF(LTRIM(RTRIM(@email)), ''),
        msft_alias = NULLIF(LTRIM(RTRIM(@msft_alias)), '')
    WHERE customer_contact_id = @customer_contact_id;

    SELECT
        CAST(1 AS BIT) AS success,
        CONCAT('Contact ID ', @customer_contact_id,
               ' updated.') AS message;
END;
GO


CREATE OR ALTER PROCEDURE wb.customer_contact_delete
    @customer_contact_id INT
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS
    (
        SELECT 1
        FROM wb.customer_contacts
        WHERE customer_contact_id = @customer_contact_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT('Contact ID ', @customer_contact_id,
                   ' not found. Nothing deleted.') AS message;
        RETURN;
    END;

    DELETE FROM wb.customer_contacts
    WHERE customer_contact_id = @customer_contact_id;

    SELECT
        CAST(1 AS BIT) AS success,
        CONCAT('Contact ID ', @customer_contact_id,
               ' deleted.') AS message;
END;
GO



CREATE OR ALTER PROCEDURE wb.get_customer_contacts
    @customer_id INT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        customer_contact_id,
        customer_id,
        full_name,
        role,
        email,
        msft_alias
    FROM wb.customer_contacts
    WHERE customer_id = @customer_id
    ORDER BY full_name, customer_contact_id;
END;
GO


drop table if exists wb.artifacts;
CREATE TABLE wb.artifacts
(
    artifact_id          INT IDENTITY(1,1) NOT NULL,
    customer_id          INT NOT NULL,

    artifact_type        VARCHAR(50) NOT NULL,
    artifact_source_id   NVARCHAR(1000) NOT NULL,

    artifact_date        DATETIME2 NULL,
    artifact_title                NVARCHAR(500) NULL,
    note                 NVARCHAR(2000) NULL,

    created_date         DATETIME2 NOT NULL
        CONSTRAINT DF_artifacts_created_date DEFAULT SYSUTCDATETIME(),

    CONSTRAINT PK_artifacts
        PRIMARY KEY (artifact_id),

    CONSTRAINT FK_artifacts_companies
        FOREIGN KEY (customer_id)
        REFERENCES wb.companies(customer_id)
);



CREATE OR ALTER PROCEDURE wb.artifact_create
    @customer_id       INT,
    @artifact_type     VARCHAR(20),
    @artifact_source_id NVARCHAR(2048),
    @artifact_date     DATETIME2(0),
    @artifact_title    NVARCHAR(500),
    @note              NVARCHAR(1000) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS
    (
        SELECT 1
        FROM wb.companies
        WHERE customer_id = @customer_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT(
                'Customer ID ',
                @customer_id,
                ' was not found. Artifact not created.'
            ) AS message,
            CAST(NULL AS INT) AS artifact_id;

        RETURN;
    END;

    IF @artifact_type NOT IN ('email', 'document')
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Artifact type must be email or document.' AS message,
            CAST(NULL AS INT) AS artifact_id;

        RETURN;
    END;

    IF NULLIF(LTRIM(RTRIM(@artifact_source_id)), '') IS NULL
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Artifact source ID cannot be blank.' AS message,
            CAST(NULL AS INT) AS artifact_id;

        RETURN;
    END;

    IF NULLIF(LTRIM(RTRIM(@artifact_title)), '') IS NULL
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Artifact title cannot be blank.' AS message,
            CAST(NULL AS INT) AS artifact_id;

        RETURN;
    END;

    INSERT INTO wb.artifacts
    (
        customer_id,
        artifact_type,
        artifact_source_id,
        artifact_date,
        artifact_title,
        note
    )
    VALUES
    (
        @customer_id,
        LOWER(LTRIM(RTRIM(@artifact_type))),
        LTRIM(RTRIM(@artifact_source_id)),
        @artifact_date,
        LTRIM(RTRIM(@artifact_title)),
        NULLIF(LTRIM(RTRIM(@note)), '')
    );

    DECLARE @artifact_id INT =
        CAST(SCOPE_IDENTITY() AS INT);

    SELECT
        CAST(1 AS BIT) AS success,
        'Artifact created.' AS message,
        @artifact_id AS artifact_id;
END;
GO


CREATE OR ALTER PROCEDURE wb.artifact_update
    @artifact_id        INT,
    @customer_id        INT,
    @artifact_type      VARCHAR(20),
    @artifact_source_id NVARCHAR(2048),
    @artifact_date      DATETIME2(0),
    @artifact_title     NVARCHAR(500),
    @note               NVARCHAR(1000) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS
    (
        SELECT 1
        FROM wb.artifacts
        WHERE artifact_id = @artifact_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT(
                'Artifact ID ',
                @artifact_id,
                ' was not found. No changes were made.'
            ) AS message;

        RETURN;
    END;

    IF NOT EXISTS
    (
        SELECT 1
        FROM wb.companies
        WHERE customer_id = @customer_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT(
                'Customer ID ',
                @customer_id,
                ' was not found. No changes were made.'
            ) AS message;

        RETURN;
    END;

    IF @artifact_type NOT IN ('email', 'document')
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Artifact type must be email or document.' AS message;

        RETURN;
    END;

    IF NULLIF(LTRIM(RTRIM(@artifact_source_id)), '') IS NULL
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Artifact source ID cannot be blank.' AS message;

        RETURN;
    END;

    IF NULLIF(LTRIM(RTRIM(@artifact_title)), '') IS NULL
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            'Artifact title cannot be blank.' AS message;

        RETURN;
    END;

    UPDATE wb.artifacts
    SET
        customer_id        = @customer_id,
        artifact_type      = LOWER(LTRIM(RTRIM(@artifact_type))),
        artifact_source_id = LTRIM(RTRIM(@artifact_source_id)),
        artifact_date      = @artifact_date,
        artifact_title     = LTRIM(RTRIM(@artifact_title)),
        note               = NULLIF(LTRIM(RTRIM(@note)), '')
    WHERE artifact_id = @artifact_id;

    SELECT
        CAST(1 AS BIT) AS success,
        CONCAT(
            'Artifact ID ',
            @artifact_id,
            ' updated.'
        ) AS message;
END;
GO


CREATE OR ALTER PROCEDURE wb.artifact_delete
    @artifact_id INT
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS
    (
        SELECT 1
        FROM wb.artifacts
        WHERE artifact_id = @artifact_id
    )
    BEGIN
        SELECT
            CAST(0 AS BIT) AS success,
            CONCAT(
                'Artifact ID ',
                @artifact_id,
                ' was not found. Nothing was deleted.'
            ) AS message;

        RETURN;
    END;

    DELETE FROM wb.artifacts
    WHERE artifact_id = @artifact_id;

    SELECT
        CAST(1 AS BIT) AS success,
        CONCAT(
            'Artifact ID ',
            @artifact_id,
            ' deleted.'
        ) AS message;
END;
GO



CREATE OR ALTER PROCEDURE wb.get_artifacts_by_customer
    @customer_id INT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        a.artifact_id,
        a.customer_id,
        a.artifact_type,
        a.artifact_source_id,
        a.artifact_date,
        a.artifact_title,
        a.note
    FROM wb.artifacts AS a
    WHERE a.customer_id = @customer_id
    ORDER BY
        a.artifact_date DESC,
        a.artifact_id DESC;
END;
GO


EXEC wb.artifact_create
    @customer_id = 1,
    @artifact_type = 'email',
    @artifact_source_id =
        N'AAQkADIyZTQwZWUwLTFhMmQtNDNmOC1iZTNjLTFlMWI0MGMwYzUxOAAQAGJHS6sfb6JCoiq3D',
    @artifact_date = '2024-08-26T16:36:00',
    @artifact_title = N'Export Solution Semantic Model Tracing',
    @note = N'Rachel introduced new feature request.';


ALTER TABLE wb.companies

ADD

    emails_last_searched_timestamp DATETIME2 NULL,
    files_last_searched_timestamp DATETIME2 NULL;
GO