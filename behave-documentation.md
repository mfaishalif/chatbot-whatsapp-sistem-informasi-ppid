===========================
Behavior Driven Development
===========================

Behavior-driven development (or BDD) is an agile software development
technique that encourages collaboration between developers, QA and
non-technical or business participants in a software project. It was
originally named in 2003 by `Dan North`__ as a response to test-driven
development (TDD), including acceptance test or customer test driven
development practices as found in extreme programming. It has `evolved over
the last few years`__.

__ https://dannorth.net/introducing-bdd
__ https://dannorth.net/2006/06/04/theres-more-to-bdd-than-evolving-tdd/

On the "Agile specifications, BDD and Testing eXchange" in November 2009 in
London, Dan North `gave the following definition of BDD`__:

  BDD is a second-generation, outside–in, pull-based, multiple-stakeholder,
  multiple-scale, high-automation, agile methodology. It describes a cycle
  of interactions with well-defined outputs, resulting in the delivery of
  working, tested software that matters.

__ https://speakerdeck.com/tastapod/selling-bdd-to-the-business

BDD focuses on obtaining a clear understanding of desired software behavior
through discussion with stakeholders. It extends TDD by writing test cases
in a natural language that non-programmers can read. Behavior-driven
developers use their native language in combination with the ubiquitous
language of domain-driven design to describe the purpose and benefit of
their code. This allows the developers to focus on why the code should be
created, rather than the technical details, and minimizes translation
between the technical language in which the code is written and the domain
language spoken by the business, users, stakeholders, project management,
etc.


BDD practices
-------------

The practices of BDD include:

- Establishing the goals of different stakeholders required for a vision to
  be implemented
- Drawing out features which will achieve those goals using feature
  injection
- Involving stakeholders in the implementation process through outside–in
  software development
- Using examples to describe the behavior of the application, or of units
  of code
- Automating those examples to provide quick feedback and regression
  testing
- Using 'should' when describing the behavior of software to help clarify
  responsibility and allow the software's functionality to be questioned
- Using 'ensure' when describing responsibilities of software to
  differentiate outcomes in the scope of the code in question from
  side-effects of other elements of code.
- Using mocks to stand-in for collaborating modules of code which have not
  yet been written


Outside–in
----------

BDD is driven by `business value`__; that is, the benefit to the business
which accrues once the application is in production. The only way in which
this benefit can be realized is through the user interface(s) to the
application, usually (but not always) a GUI.

__ https://lizkeogh.com/2007/06/13/bdd-tdd-done-well/

In the same way, each piece of code, starting with the UI, can be
considered a stakeholder of the other modules of code which it uses. Each
element of code provides some aspect of behavior which, in collaboration
with the other elements, provides the application behavior.

The first piece of production code that BDD developers implement is the UI.
Developers can then benefit from quick feedback as to whether the UI looks
and behaves appropriately. Through code, and using principles of good
design and refactoring, developers discover collaborators of the UI, and of
every unit of code thereafter. This helps them adhere to the principle of
YAGNI, since each piece of production code is required either by the
business, or by another piece of code already written.


The Gherkin language
--------------------

The requirements of a retail application might be, "Refunded or exchanged
items should be returned to stock." In BDD, a developer or QA engineer
might clarify the requirements by breaking this down into specific
examples. The language of the examples below is called Gherkin and is used
by *behave* as well as many other tools.

.. code-block:: gherkin

 Scenario: Refunded items should be returned to stock
   Given a customer previously bought a black sweater from me
     and I currently have three black sweaters left in stock.
    When he returns the sweater for a refund
    then I should have four black sweaters in stock.,

 Scenario: Replaced items should be returned to stock
   Given that a customer buys a blue garment
     and I have two blue garments in stock
     and three black garments in stock.
    When he returns the garment for a replacement in black,
    then I should have three blue garments in stock
     and two black garments in stock.

Each scenario is an example, designed to illustrate a specific aspect of behavior of the application.

When discussing the scenarios, participants question whether the outcomes
described always result from those events occurring in the given context.
This can `help to uncover further scenarios which clarify the
requirements`__. For instance, a domain expert noticing that refunded items
are not always returned to stock might reword the requirements as "Refunded
or replaced items should be returned to stock, unless faulty.".

__ https://dannorth.net/whats-in-a-story

This in turn helps participants to pin down the scope of requirements,
which leads to better estimates of how long those requirements will take to
implement.

The words "Given", "When" and "Then" are often used to help drive out the
scenarios, but are not mandatory.

These scenarios can also be automated, if an appropriate tool exists to
allow automation at the UI level. If no such tool exists then it may be
possible to automate at the next level in, i.e.: if an MVC design pattern
has been used, the level of the Controller.


Programmer-domain examples and behavior
---------------------------------------

The same principles of examples, using contexts, events and outcomes are
used to drive development at the level of abstraction of the programmer, as
opposed to the business level. For instance, the following examples
describe different aspects of the list's behavior:

.. code-block:: gherkin

 Scenario: New lists are empty
   Given a new list
    then the list should be empty.

 Scenario: Lists with things in them are not empty.
   Given a new list
    when we add an object
    then the list should not be empty.

Both these examples are required to describe the boolean nature of a list
in Python and to derive the benefit of the nature. These examples are
usually automated using TDD frameworks. In BDD these examples are often
encapsulated in a single method, with the name of the method being a
complete description of the behavior. Both examples are required for the
code to be valuable, and encapsulating them in this way makes it easy to
question, remove or change the behavior.

For instance as unit tests, the above examples might become:

.. code-block:: python

 class TestList(object):
    def test_empty_list_is_false(self):
        list = []
        assertEqual(bool(list), False)

    def test_populated_list_is_true(self):
        list = []
        list.append('item')
        assertEqual(bool(list), True)

.. Other practitioners[who?], particularly in the Ruby community, prefer to split these into two separate examples, based on separate contexts for when the list is empty or has items in. This technique is based on Dave Astels' practice, "One assertion per test"[12].
.. 12. https://techblog.daveastels.com/tag/bdd/

Sometimes the difference between the context, events and outcomes is made more explicit. For instance:

.. code-block:: python

 class TestWindow(object):
    def test_window_close(self):
        # Given
        window = gui.Window("My Window")
        frame = gui.Frame(window)

        # When
        window.close()

        # Then
        assert_(not frame.isVisible())

However the example is phrased, the effect describes the behavior of the
code in question. For instance, from the examples above one can derive:

- lists should know when they are empty
- window.close() should cause contents to stop being visible

The description is intended to be useful if the test fails, and to provide
documentation of the code's behavior. Once the examples have been written
they are then run and the code implemented to make them work in the same
way as TDD. The examples then become part of the suite of regression tests.


Using mocks
-----------

BDD proponents claim that the use of "should" and "ensureThat" in BDD
examples encourages developers to question whether the responsibilities
they're assigning to their classes are appropriate, or whether they can be
delegated or moved to another class entirely. Practitioners use an object
which is simpler than the collaborating code, and provides the same
interface but more predictable behavior. This is injected into the code
which needs it, and examples of that code's behavior are written using this
object instead of the production version.

These objects can either be created by hand, or created using a
mocking framework such as :pypi:`mock`.

Questioning responsibilities in this way, and using mocks to fulfill the
required roles of collaborating classes, encourages the use of Role-based
Interfaces. It also helps to keep the classes small and loosely coupled.


Acknowledgement
---------------

This text is partially taken from the wikipedia text on `Behavior Driven
Development`_ with modifications where appropriate to be more specific to
*behave* and Python.

.. _`Behavior Driven Development`: https://en.wikipedia.org/wiki/Behavior_Driven_Development

.. _tutorial:

========
Tutorial
========

First, :doc:`install behave <install>`.

Now make a directory called "features". In that directory create a file
called "tutorial.feature" containing:

.. code-block:: gherkin

 Feature: showing off behave

   Scenario: run a simple test
      Given we have behave installed
       When we implement a test
       Then behave will test it for us!

Make a new directory called "features/steps". In that directory create a
file called "tutorial.py" containing:

.. code-block:: python

    from behave import *

    @given('we have behave installed')
    def step_impl(context):
        pass

    @when('we implement a test')
    def step_impl(context):
        assert True is not False

    @then('behave will test it for us!')
    def step_impl(context):
        assert context.failed is False

Run behave::

    % behave
    Feature: showing off behave # features/tutorial.feature:1

      Scenario: run a simple test        # features/tutorial.feature:3
        Given we have behave installed   # features/steps/tutorial.py:3
        When we implement a test         # features/steps/tutorial.py:7
        Then behave will test it for us! # features/steps/tutorial.py:11

    1 feature passed, 0 failed, 0 skipped
    1 scenario passed, 0 failed, 0 skipped
    3 steps passed, 0 failed, 0 skipped, 0 undefined

Now, continue reading to learn how to make the most of *behave*.


Features
========

*behave* operates on directories containing:

1. `feature files`_ written by your Business Analyst / Sponsor / whoever
   with your behaviour scenarios in it, and
2. a "steps" directory with `Python step implementations`_ for the
   scenarios.

You may optionally include some `environmental controls`_ (code to run
before and after steps, scenarios, features or the whole shooting
match).

The minimum requirement for a features directory is::

  features/
  features/everything.feature
  features/steps/
  features/steps/steps.py

A more complex directory might look like::

  features/
  features/signup.feature
  features/login.feature
  features/account_details.feature
  features/environment.py
  features/steps/
  features/steps/website.py
  features/steps/utils.py

If you're having trouble setting things up and want to see what *behave* is
doing in attempting to find your features use the "-v" (verbose)
command-line switch.


Feature Files
=============

A feature file has a :ref:`natural language format <chapter.gherkin>`
describing a feature or part of a feature with representative examples of
expected outcomes.
They're plain-text (encoded in UTF-8) and look something like:

.. code-block:: gherkin

  Feature: Fight or flight
    In order to increase the ninja survival rate,
    As a ninja commander
    I want my ninjas to decide whether to take on an
    opponent based on their skill levels

    Scenario: Weaker opponent
      Given the ninja has a third level black-belt
       When attacked by a samurai
       Then the ninja should engage the opponent

    Scenario: Stronger opponent
      Given the ninja has a third level black-belt
       When attacked by Chuck Norris
       Then the ninja should run for his life

The "Given", "When" and "Then" parts of this prose form the actual steps
that will be taken by *behave* in testing your system. These map to `Python
step implementations`_. As a general guide:

**Given** we *put the system in a known state* before the
user (or external system) starts interacting with the system (in the When
steps). Avoid talking about user interaction in givens.

**When** we *take key actions* the user (or external system) performs. This
is the interaction with your system which should (or perhaps should not)
cause some state to change.

**Then** we *observe outcomes*.

You may also include "And" or "But" as a step - these are renamed by *behave*
to take the name of their preceding step, so:

.. code-block:: gherkin

    Scenario: Stronger opponent
      Given the ninja has a third level black-belt
       When attacked by Chuck Norris
       Then the ninja should run for his life
        And fall off a cliff

In this case *behave* will look for a step definition for
``"Then fall off a cliff"``.


Scenario Outlines
-----------------

Sometimes a scenario should be run with a number of variables giving a set
of known states, actions to take and expected outcomes, all using the same
basic actions. You may use a Scenario Outline to achieve this:

.. code-block:: gherkin

  Scenario Outline: Blenders
     Given I put <thing> in a blender,
      When I switch the blender on
      Then it should transform into <other thing>

   Examples: Amphibians
     | thing         | other thing |
     | Red Tree Frog | mush        |

   Examples: Consumer Electronics
     | thing         | other thing |
     | iPhone        | toxic waste |
     | Galaxy Nexus  | toxic waste |

*behave* will run the scenario once for each (non-heading) line appearing
in the example data tables.


Step Data
---------

Sometimes it's useful to associate a table of data with your step.

Any text block following a step wrapped in ``"""`` lines will be associated
with the step. For example:

.. code-block:: gherkin

   Scenario: some scenario
     Given a sample text loaded into the frobulator
        """
        Lorem ipsum dolor sit amet, consectetur adipisicing elit, sed do
        eiusmod tempor incididunt ut labore et dolore magna aliqua.
        """
    When we activate the frobulator
    Then we will find it similar to English

The text is available to the Python step code as the ".text" attribute
in the :class:`~behave.runner.Context` variable passed into each step
function.

You may also associate a table of data with a step by simply entering it,
indented, following the step. This can be useful for loading specific
required data into a model.

.. code-block:: gherkin

   Scenario: some scenario
     Given a set of specific users
        | name      | department  |
        | Barry     | Beer Cans   |
        | Pudey     | Silly Walks |
        | Two-Lumps | Silly Walks |

    When we count the number of people in each department
    Then we will find two people in "Silly Walks"
     But we will find one person in "Beer Cans"

The table is available to the Python step code as the ".table" attribute
in the :class:`~behave.runner.Context` variable passed into each step
function. The table for the example above could be accessed like so:

.. code-block:: python

    @given('a set of specific users')
    def step_impl(context):
        for row in context.table:
            model.add_user(name=row['name'], department=row['department'])

There's a variety of ways to access the table data - see the
:class:`~behave.model.Table` API documentation for the full details.


.. _docid.tutorial.python-step-implementations:

Python Step Implementations
===========================

Steps used in the scenarios are implemented in Python files in the "steps"
directory. You can call these whatever you like as long as they use
the python ``*.py`` file extension. You don't need to tell *behave* which
ones to use - it'll use all of them.

The full detail of the Python side of *behave* is in the
:doc:`API documentation <api>`.

Steps are identified using decorators which match the predicate from the
feature file: **given**, **when**, **then** and **step** (variants with Title case are also
available if that's your preference.) The decorator accepts a string
containing the rest of the phrase used in the scenario step it belongs to.

Given a Scenario:

.. code-block:: gherkin

  Scenario: Search for an account
     When I search for a valid account
     Then I will see the account details

Step code implementing the two steps here might look like
(using selenium webdriver and some other helpers):

.. code-block:: python

    @when('I search for a valid account')
    def step_impl(context):
        context.browser.get('http://localhost:8000/index')
        form = get_element(context.browser, tag='form')
        get_element(form, name="msisdn").send_keys('61415551234')
        form.submit()

    @then('I will see the account details')
    def step_impl(context):
        elements = find_elements(context.browser, id='no-account')
        eq_(elements, [], 'account not found')
        h = get_element(context.browser, id='account-head')
        ok_(h.text.startswith("Account 61415551234"),
            'Heading %r has wrong text' % h.text)

The ``step`` decorator matches the step to *any* step type, "given", "when"
or "then". The "and" and "but" step types are renamed internally to take
the preceding step's keyword (so an "and" following a "given" will become a
"given" internally and use a **given** decorated step).

.. note::

      Step function names do not need to have a unique symbol name, because the
      text matching selects the step function from the step registry before it is
      called as anonymous function.  Hence, when *behave* prints out the missing
      step implementations in a test run, it uses "step_impl" for all functions
      by default.

If you find you'd like your step implementation to invoke another step you
may do so with the :class:`~behave.runner.Context` method
:func:`~behave.runner.Context.execute_steps`.

This function allows you to, for example:

.. code-block:: python

    @when('I do the same thing as before')
    def step_impl(context):
        context.execute_steps('''
            when I press the big red button
             and I duck
        ''')

This will cause the "when I do the same thing as before" step to execute
the other two steps as though they had also appeared in the scenario file.


.. _docid.tutorial.step-parameters:
.. _`step parameters`:

Step Parameters
---------------

Steps sometimes include very common phrases with only one variation
(one word is different or some words are different).
For example:

.. code-block:: gherkin

    # -- FILE: features/example_step_parameters.feature
    Scenario: look up a book
      When I search for a valid book
      Then the result page will include "success"

    Scenario: look up an invalid book
      When I search for a invalid book
      Then the result page will include "failure"

You can define one Python step-definition that handles both cases by using `step parameters`_ .
In this case, the *Then* step verifies the ``context.response`` parameter
that was stored in the ``context`` by the *When* step:

.. code-block:: python

    # -- FILE: features/steps/example_steps_with_step_parameters.py
    # HINT: Step-matcher "parse" is the DEFAULT step-matcher class.
    from behave import then

    @then('the result page will include "{text}"')
    def step_impl(context, text):
        if text not in context.response:
            fail('%r not in %r' % (text, context.response))

There are several step-matcher classes available in **behave**
that can be used for `step parameters`_.
You can select another step-matcher class by using
the :func:`behave.use_step_matcher()` function:

.. code-block:: python

    # -- FILE: features/steps/example_use_step_matcher_in_steps.py
    # HINTS:
    #   * "parse" in the DEFAULT step-matcher
    #   * Use "use_step_matcher(...)" in "features/environment.py" file
    #     to define your own own default step-matcher.
    from behave import given, when, use_step_matcher

    use_step_matcher("cfparse")

    @given('some event named "{event_name}" happens')
    def step_given_some_event_named_happens(context, event_name):
        pass    # ... DETAILS LEFT OUT HERE.

    use_step_matcher("re")

    @when('a person named "(?P<name>...)" enters the room')
    def step_when_person_enters_room(context, name):
        pass    # ... DETAILS LEFT OUT HERE.


Step-matchers
--------------

There are several step-matcher classes available in **behave**
that can be used for parsing `step parameters`_:

* **parse** (default step-matcher class, based on: :pypi:`parse`):
* **cfparse** (extends: :pypi:`parse`, requires: :pypi:`parse_type`):
* **re** (step-matcher class is based on regular expressions):


Step-matcher: parse
~~~~~~~~~~~~~~~~~~~

This step-matcher class provides a parser based on: :pypi:`parse` module.

It provides a simple parser that replaces regular expressions
for step parameters with a readable syntax like ``{param:Type}``.

The syntax is inspired by the Python builtin ``string.format()`` function.
Step parameters must use the named fields syntax of :pypi:`parse`
in step definitions. The named fields are extracted,
optionally type converted and then used as step function arguments.

FEATURES:

* Supports named step parameters (and unnamed step parameters)
* Supports **type conversions** by using type converters
  (see :func:`~behave.register_type()`).


Step-matcher: cfparse
~~~~~~~~~~~~~~~~~~~~~

This step-matcher class extends the ``parse`` step-matcher
and provides an extended parser with "Cardinality Field" (CF) support.

It automatically creates missing type converters for other cardinalities
as long as a type converter for cardinality=1 is provided.

It supports parse expressions like:

* ``{values:Type+}`` (cardinality=1..N, many)
* ``{values:Type*}`` (cardinality=0..N, many0)
* ``{value:Type?}``  (cardinality=0..1, optional).

FEATURES:

* Supports named step parameters (and unnamed step parameters)
* Supports **type conversions** by using type converters
  (see :func:`~behave.register_type()`).



Step-matcher: re
~~~~~~~~~~~~~~~~~~~~~

This step-matcher provides step-matcher class is based on regular expressions.
It uses full regular expressions to parse the clause text.
You will need to use named groups "(?P<name>...)" to define the variables pulled
from the text and passed to your ``step()`` function.

.. hint:: Type conversion is **not supported**.

    A step function writer may implement type conversion
    inside the step function (implementation).


To specify which parser to use,
call the :func:`~behave.use_step_matcher()` function with the name
of the step-matcher class to use.

You can change the step-matcher class at any time to suit your needs.
The following step-definitions use the current step-matcher class.

FEATURES:

* Supports named step parameters (and unnamed step parameters)
* Supports no type conversions

VARIANTS:

* ``"re0"``: Provides a regex matcher that is compatible with ``cucumber``
  (regex based step-matcher).


Context
-------

You'll have noticed the "context" variable that's passed around. It's a
clever place where you and *behave* can store information to share around.
It runs at three levels, automatically managed by *behave*.

When *behave* launches into a new feature or scenario it adds a new layer
to the context, allowing the new activity level to add new values, or
overwrite ones previously defined, for the duration of that activity. These
can be thought of as scopes.

You can define values in your `environmental controls`_ file which may be
set at the feature level and then overridden for some scenarios. Changes
made at the scenario level won't permanently affect the value set at the
feature level.

You may also use it to share values between steps. For example, in some
steps you define you might have:

.. code-block:: python

    @when('I request a new widget for an account via SOAP')
    def step_impl(context):
        client = Client("http://127.0.0.1:8000/soap/")
        context.response = client.Allocate(customer_first='Firstname',
            customer_last='Lastname', colour='red')

    @then('I should receive an OK SOAP response')
    def step_impl(context):
        eq_(context.response['ok'], 1)

There's also some values added to the context by *behave* itself:

**table**
  This holds any table data associated with a step.

**text**
  This holds any multi-line text associated with a step.

**failed**
  This is set at the root of the context when any step fails. It is
  sometimes useful to use this combined with the ``--stop`` command-line
  option to prevent some mis-behaving resource from being cleaned up in an
  ``after_feature()`` or similar (for example, a web browser being driven
  by Selenium.)

The *context* variable in all cases is an instance of
:class:`behave.runner.Context`.


.. _docid.tutorial.environmental-controls:

Environmental Controls
======================

The environment.py module may define code to run before and after certain
events during your testing:

**before_step(context, step), after_step(context, step)**
  These run before and after every step.
**before_scenario(context, scenario), after_scenario(context, scenario)**
  These run before and after each scenario is run.
**before_feature(context, feature), after_feature(context, feature)**
  These run before and after each feature file is exercised.
**before_tag(context, tag), after_tag(context, tag)**
  These run before and after a section tagged with the given name. They are
  invoked for each tag encountered in the order they're found in the
  feature file. See  `controlling things with tags`_.
**before_all(context), after_all(context)**
  These run before and after the whole shooting match.

The feature, scenario and step objects represent the information parsed
from the feature file. They have a number of attributes:

**keyword**
  "Feature", "Scenario", "Given", etc.
**name**
  The name of the step (the text after the keyword.)
**tags**
  A list of the tags attached to the section or step.
  See `controlling things with tags`_.
**filename** and **line**
  The file name (or "<string>") and line number of the statement.

A common use-case for environmental controls might be to set up a web
server and browser to run all your tests in. For example:

.. code-block:: python

    # -- FILE: features/environment.py
    from behave import fixture, use_fixture
    from behave4my_project.fixtures import wsgi_server
    from selenium import webdriver

    @fixture
    def selenium_browser_chrome(context):
        # -- HINT: @behave.fixture is similar to @contextlib.contextmanager
        context.browser = webdriver.Chrome()
        yield context.browser
        # -- CLEANUP-FIXTURE PART:
        context.browser.quit()

    def before_all(context):
        use_fixture(wsgi_server, context, port=8000)
        use_fixture(selenium_browser_chrome, context)
        # -- HINT: CLEANUP-FIXTURE is performed after after_all() hook is called.

    def before_feature(context, feature):
        model.init(environment='test')


.. code-block:: python

    # -- FILE: behave4my_project/fixtures.py
    # ALTERNATIVE: Place fixture in "features/environment.py" (but reuse is harder)
    from behave import fixture
    import threading
    from wsgiref import simple_server
    from my_application import model
    from my_application import web_app

    @fixture
    def wsgi_server(context, port=8000):
        context.server = simple_server.WSGIServer(('', port))
        context.server.set_app(web_app.main(environment='test'))
        context.thread = threading.Thread(target=context.server.serve_forever)
        context.thread.start()
        yield context.server
        # -- CLEANUP-FIXTURE PART:
        context.server.shutdown()
        context.thread.join()


Of course, if you wish, you could have a new browser for each feature, or to
retain the database state between features or even initialise the database
for each scenario.


.. _`controlling things with tags`:

Controlling Things With Tags
============================

You may also "tag" parts of your feature file. At the simplest level this
allows *behave* to selectively check parts of your feature set.

Given a feature file with:

.. code-block:: gherkin

  Feature: Fight or flight
    In order to increase the ninja survival rate,
    As a ninja commander
    I want my ninjas to decide whether to take on an
    opponent based on their skill levels

    @slow
    Scenario: Weaker opponent
      Given the ninja has a third level black-belt
      When attacked by a samurai
      Then the ninja should engage the opponent

    Scenario: Stronger opponent
      Given the ninja has a third level black-belt
      When attacked by Chuck Norris
      Then the ninja should run for his life

then running ``behave --tags=slow`` will run just the scenarios tagged
``@slow``. If you wish to check everything *except* the slow ones then you
may run ``behave --tags="not @slow"``.

Another common use-case is to tag a scenario you're working on with
``@wip`` and then ``behave --tags=wip`` to just test that one case.

Tag selection on the command-line may be combined:

* ``--tags="@wip or @slow"``
   This will select all the cases tagged *either* "wip" or "slow".

* ``--tags="@wip and @slow"``
   This will select all the cases tagged *both* "wip" and "slow".

If a feature or scenario is tagged and then skipped because of a
command-line control then the *before_* and *after_* environment functions
will not be called for that feature or scenario. Note that *behave* has
additional support specifically for testing `works in progress`_.

The tags attached to a feature and scenario are available in
the environment functions via the "feature" or "scenario" object passed to
them. On those objects there is an attribute called "tags" which is a list
of the tag names attached, in the order they're found in the features file.

There are also `environmental controls`_ specific to tags, so in the above
example *behave* will attempt to invoke an ``environment.py`` function
``before_tag`` and ``after_tag`` before and after the Scenario tagged
``@slow``, passing in the name "slow". If multiple tags are present then
the functions will be called multiple times with each tag in the order
they're defined in the feature file.

Re-visiting the example from above; if only some of the features required a
browser and web server then you could tag them ``@fixture.browser``:

.. code-block:: python

    # -- FILE: features/environment.py
    # HINT: Reusing some code parts from above.
    ...

    def before_feature(context, feature):
        model.init(environment='test')
        if "fixture.browser" in feature.tags:
            use_fixture(wsgi_server, context)
            use_fixture(selenium_browser_chrome, context)


Works In Progress
=================

*behave* supports the concept of a highly-unstable "work in progress"
scenario that you're actively developing. This scenario may produce strange
logging, or odd output to stdout or just plain interact in unexpected ways
with *behave*'s scenario runner.

To make testing such scenarios simpler we've implemented a "-w"
command-line flag. This flag:

1. turns off stdout capture
2. turns off logging capture; you will still need to configure your own
   logging handlers - we recommend a ``before_all()`` with:

   .. code-block:: python

    if not context.config.log_capture:
        logging.basicConfig(level=logging.DEBUG)

3. turns off pretty output - no ANSI escape sequences to confuse your
   scenario's output
4. only runs scenarios tagged with "@wip"
5. stops at the first error


Fixtures
===================================

Fixtures simplify the setup/cleanup tasks that are often needed during test execution.

.. code-block:: python

    # -- FILE: behave4my_project/fixtures.py  (or in: features/environment.py)
    from behave import fixture
    from somewhere.browser.firefox import FirefoxBrowser

    # -- FIXTURE: Use generator-function
    @fixture
    def browser_firefox(context, timeout=30, **kwargs):
        # -- SETUP-FIXTURE PART:
        context.browser = FirefoxBrowser(timeout, **kwargs)
        yield context.browser
        # -- CLEANUP-FIXTURE PART:
        context.browser.shutdown()

See :ref:`docid.fixtures` for more information.


.. index::
    single: debug-on-error

.. _debug-on-error:

Debug-on-Error (in Case of Step Failures)
=========================================

A "debug on error/failure" functionality can easily be provided,
by using the ``after_step()`` hook.
The debugger is started when a step fails.

It is in general a good idea to enable this functionality only when needed
(in interactive mode). The functionality is enabled (in this example)
by using the user-specific configuration data. A user can:

  * provide a userdata define on command-line
  * store a value in the "behave.userdata" section of behave's configuration file

.. code-block:: python

    # -- FILE: features/environment.py
    # USE: behave -D BEHAVE_DEBUG_ON_ERROR         (to enable  debug-on-error)
    # USE: behave -D BEHAVE_DEBUG_ON_ERROR=yes     (to enable  debug-on-error)
    # USE: behave -D BEHAVE_DEBUG_ON_ERROR=no      (to disable debug-on-error)

    BEHAVE_DEBUG_ON_ERROR = False

    def setup_debug_on_error(userdata):
        global BEHAVE_DEBUG_ON_ERROR
        BEHAVE_DEBUG_ON_ERROR = userdata.getbool("BEHAVE_DEBUG_ON_ERROR")

    def before_all(context):
        setup_debug_on_error(context.config.userdata)

    def after_step(context, step):
        if BEHAVE_DEBUG_ON_ERROR and step.status == "failed":
            # -- ENTER DEBUGGER: Zoom in on failure location.
            # NOTE: Use IPython debugger, same for pdb (basic python debugger).
            import ipdb
            ipdb.post_mortem(step.exc_traceback)

Installation
============

Using pip (or ...)
------------------

:Category: Stable version
:Precondition: :pypi:`pip` (or :pypi:`setuptools`) is installed

Execute the following command to install :pypi:`behave` with :pypi:`pip`:

    pip install behave

To update an already installed :pypi:`behave` version, use:

    pip install -U behave


.. hint::

    See also `pip related information`_ for installing Python packages.

.. _`pip related information`:  https://pip.pypa.io/en/latest/installation/


Using a Source Distribution
---------------------------

After unpacking the :pypi:`behave` source distribution,
enter the newly created directory "behave-<version>" and run::

    pip install .


Using the GitHub Repository
---------------------------

:Category: Bleeding edge
:Precondition: :pypi:`pip` is installed

Run the following command
to install the newest version from the `GitHub repository`_::

    pip install git+https://github.com/behave/behave

To install a tagged version from the `GitHub repository`_, use::

    pip install git+https://github.com/behave/behave@<TAG>

where <TAG> is the placeholder for an `existing tag`_.

When installing extras, use ``<TAG>#egg=behave[...]``, e.g.::

    pip install git+https://github.com/behave/behave@v1.3.1#egg=behave[develop]

.. _`GitHub repository`: https://github.com/behave/behave
.. _`existing tag`:      https://github.com/behave/behave/tags


Optional Dependencies
---------------------

If needed, additional dependencies ("extras") can be installed using
``pip install`` with one of the following installation targets.

======================= ===================================================================
Installation Target     Description
======================= ===================================================================
``behave[docs]``        Include packages needed for building Behave's documentation.
``behave[develop]``     Optional packages helpful for local development.
``behave[formatters]``  Install formatters from `behave-contrib`_ to extend the list of
                        :ref:`formatters <id.appendix.formatters>` provided by default.
======================= ===================================================================

.. _`behave-contrib`: https://github.com/behave-contrib
.. _`pep-518`: https://peps.python.org/pep-0518/#tool-table


Specify Dependency to "behave"
------------------------------

Use the following recipe in the ``"pyproject.toml"`` config-file if:

* your project depends on `behave`_ and
* you use a ``version`` from the git-repository (or a ``git branch``)

EXAMPLE:

.. code-block:: toml

    # -- FILE: my-project/pyproject.toml
    # SCHEMA: Use "behave" from git-repository (instead of: https://pypi.org/ )
    #   "behave @ git+https://github.com/behave/behave.git@<TAG>"
    #   "behave @ git+https://github.com/behave/behave.git@<BRANCH>"
    #   "behave[VARIANT] @ git+https://github.com/behave/behave.git@<TAG>" # with VARIANT=develop, docs, ...
    # SEE: https://peps.python.org/pep-0508/

    [project]
    name = "my-project"
    dependencies = [
        "behave @ git+https://github.com/behave/behave.git@v1.3.1",
        # OR: "behave[develop] @ git+https://github.com/behave/behave.git@main",
    ]


.. _behave: https://github.com/behave/behave

=====================
Feature Testing Setup
=====================

.. if you change any headings in here make sure you haven't broken the
   cross-references in the API documentation or module docstrings!

Feature Testing Layout
======================

*behave* works with three types of files:

1. :ref:`Feature files <docid.gherkin>` written by your Business Analyst / Sponsor / whoever
   with your behaviour scenarios in it, and
2. a "steps" directory with :ref:`Python step implementations <docid.tutorial.python-step-implementations>` for the
   scenarios.
3. optionally some :ref:`environmental controls <docid.tutorial.environmental-controls>` (code to run before and after
   steps, scenarios, features or the whole shooting match).


These files are typically stored in a directory called "features". The
minimum requirement for a features directory is::

    +--features/
    |   +--steps/       # -- Steps directory
    |   |    +-- *.py   # -- Step implementation or use step-library python files.
    |   +-- *.feature   # -- Feature files.

A more complex directory might look like::

  +-- features/
  |     +-- steps/
  |     |    +-- website_steps.py
  |     |    +-- utils.py
  |     |
  |     +-- environment.py      # -- Environment file with behave hooks, etc.
  |     +-- signup.feature
  |     +-- login.feature
  |     +-- account_details.feature


Layout Variations
-----------------

*behave* has some flexibility built in. It will actually try quite hard to
find feature specifications. When launched you may pass on the command
line:

**nothing**
  In the absence of any information *behave* will attempt to load your
  features from a subdirectory called "features" in the directory you launched
  *behave*.

**a features directory path**
  This is the path to a features directory laid out as described above. It may be called
  anything but *must* contain at least one "*name*.feature" file and a directory
  called "steps". The "environment.py" file, if present, must be in the same
  directory that contains the "steps" directory (not *in* the "steps"
  directory).

**the path to a "*name*.feature" file**
  This tells *behave* where to find the feature file. To find the steps
  directory *behave* will look in the directory containing the feature
  file. If it is not present, *behave* will look in the parent directory,
  and then its parent, and so on until it hits the root of the filesystem.
  The "environment.py" file, if present, must be in the same directory
  that contains the "steps" directory (not *in* the "steps" directory).

**a directory containing your feature files**
  Similar to the approach above, you're identifying the directory where your
  "*name*.feature" files are, and if the "steps" directory is not in the
  same place then *behave* will search for it just like above. This allows
  you to have a layout like::

   +--tests/
   |    +-- steps/
   |    |    +-- use_steplib_xyz.py
   |    |    +-- website_steps.py
   |    |    +-- utils.py
   |    +-- environment.py
   |    +-- signup.feature
   |    +-- login.feature
   |    +-- account_details.feature

  Note that with this approach, if you want to execute *behave* without having
  to explicitly specify the directory (first option) you can set the ``paths``
  setting in your :ref:`configuration file <docid.behave.configuration-files>`
  (e.g. ``paths=tests``).

If you're having trouble setting things up and want to see what *behave* is
doing in attempting to find your features use the "-v" (verbose)
command-line switch.


.. _docid.gherkin:
.. _chapter.gherkin:

Gherkin: Feature Testing Language
=================================

*behave* `features`_ are written using a language called `Gherkin`_ (with
`some modifications`_) and are named "*name*.feature".

.. _`some modifications`: #modifications-to-the-gherkin-standard

These files should be written using natural language - ideally by the
non-technical business participants in the software project. Feature files
serve two purposes – documentation and automated tests.

It is very flexible but has a few simple rules that writers need to adhere to.

Line endings terminate statements (eg, steps). Either spaces or tabs may be
used for indentation (but spaces are more portable). Indentation is almost
always ignored - it's a tool for the feature writer to express some
structure in the text. Most lines start with a keyword ("Feature",
"Scenario", "Given", ...)

Comment lines are allowed anywhere in the file. They begin with zero or
more spaces, followed by a sharp sign (#) and some amount of text.

.. _`gherkin`: https://docs.cucumber.io/gherkin/reference/


Features
--------

Features are composed of scenarios. They may optionally have a description,
a background and a set of tags. In its simplest form a feature looks like:

.. code-block:: gherkin

  Feature: feature name

    Scenario: some scenario
      Given some condition
       Then some result is expected.

In all its glory it could look like:

.. code-block:: gherkin

  @tags @tag
  Feature: feature name
    description
    further description

    Background: some requirement of this test
      Given some setup condition
        And some other setup action

    Scenario: some scenario
        Given some condition
         When some action is taken
         Then some result is expected.

    Scenario: some other scenario
        Given some other condition
         When some action is taken
         Then some other result is expected.

    Scenario: ...

The feature name should just be some reasonably descriptive title for the
feature being tested, like "the message posting interface". The following
description is optional and serves to clarify any potential confusion or
scope issue in the feature name. The description is for the benefit of
humans reading the feature text.

.. any other advice we could include here?

The Background part and the Scenarios will be discussed in the following sections.


Background
----------

A background consists of a series of steps similar to `scenarios`_.
It allows you to add some context to the scenarios of a feature.
A background is executed before each scenario of this feature but after any
of the before hooks. It is useful for performing setup operations like:

* logging into a web browser or
* setting up a database with test data used by the scenarios.

The background description is for the benefit of humans reading the feature text.
Again the background name should just be a reasonably descriptive title
for the background operation being performed or requirement being met.

A background section may exist only once within a feature file.
In addition, a background must be defined before any scenario or
scenario outline.

It contains `steps`_ as described below.

**Good practices for using Background**

Don’t use "Background" to set up complicated state unless that state is actually something the client needs to know.
 For example, if the user and site names don’t matter to the client, you
 should use a high-level step such as "Given that I am logged in as a site
 owner".

Keep your "Background" section short.
 You’re expecting the user to actually remember this stuff when reading
 your scenarios. If the background is more than 4 lines long, can you move
 some of the irrelevant details into high-level steps? See :ref:`calling steps
 from other steps <docid.api.calling-steps-from-other-steps>`.

Make your "Background" section vivid.
 You should use colorful names and try to tell a story, because the human
 brain can keep track of stories much better than it can keep track of
 names like "User A", "User B", "Site 1", and so on.

Keep your scenarios short, and don’t have too many.
 If the background section has scrolled off the screen, you should think
 about using higher-level steps, or splitting the features file in two.

.. _`Cucumber Background description`: https://docs.cucumber.io/gherkin/reference/#background


Scenarios
---------

Scenarios describe the discrete behaviours being tested. They are given a
title which should be a reasonably descriptive title for the scenario being
tested. The scenario description is for the benefit of humans reading the
feature text.

Scenarios are composed of a series of `steps`_ as described below. The
steps typically take the form of "given some condition" "then we expect
some test will pass." In this simplest form, a scenario might be:

.. code-block:: gherkin

 Scenario: we have some stock when we open the store
   Given that the store has just opened
    then we should have items for sale.

There may be additional conditions imposed on the scenario, and these would
take the form of "when" steps following the initial "given" condition. If
necessary, additional "and" or "but" steps may also follow the "given",
"when" and "then" steps if more conditions need to be tested. A more complex example
of a scenario might be:

.. code-block:: gherkin

    Scenario: Replaced items should be returned to stock
      Given that a customer buys a blue garment
        and I have two blue garments in stock
        but I have no red garments in stock
        and three black garments in stock.
       When he returns the garment for a replacement in black,
       then I should have three blue garments in stock
        and no red garments in stock,
        and two black garments in stock.


It is good practise to have a scenario test only one behaviour or desired
outcome.

Scenarios contain `steps`_ as described below.


Scenario Outlines
-----------------

These may be used when you have a set of expected conditions and outcomes
to go along with your scenario `steps`_.

An outline includes keywords in the step definitions which are filled in
using values from example tables. You may have a number of example tables
in each scenario outline.

.. code-block:: gherkin

  Scenario Outline: Blenders
     Given I put <thing> in a blender,
      when I switch the blender on
      then it should transform into <other thing>

   Examples: Amphibians
     | thing         | other thing |
     | Red Tree Frog | mush        |

   Examples: Consumer Electronics
     | thing         | other thing |
     | iPhone        | toxic waste |
     | Galaxy Nexus  | toxic waste |

*behave* will run the scenario once for each (non-heading) line appearing
in the example data tables.

The values to replace are determined using the name appearing in the angle
brackets "<*name*>" which must match a headings of the example tables. The
name may include almost any character, though not the close angle bracket
">".

Substitution may also occur in `step data`_ if the "<*name*>" texts appear
within the step data text or table cells.


Steps
-----

Steps take a line each and begin with a *keyword* - one of "given", "when",
"then", "and" or "but".

In a formal sense the keywords are all Title Case, though some languages
allow all-lowercase keywords where that makes sense.

Steps should not need to contain significant degree of detail about the
mechanics of testing; that is, instead of:

.. code-block:: gherkin

    Given a browser client is used to load the URL "https://website.example/website/home.html"

the step could instead simply say:

.. code-block:: gherkin

    Given we are looking at the home page


Steps are implemented using Python code which is implemented in the "steps"
directory in Python modules (files with Python code which are named
"*name*.py".) The naming of the Python modules does not matter. *All* modules
in the "steps" directory will be imported by *behave* at startup to
discover the step implementations.

Given, When, Then (And, But)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

*behave* doesn't technically distinguish between the various kinds of steps.
However, we strongly recommend that you do! These words have been carefully
selected for their purpose, and you should know what the purpose is to get
into the BDD mindset.

Given
"""""

The purpose of givens is to **put the system in a known state** before the
user (or external system) starts interacting with the system (in the When
steps). Avoid talking about user interaction in givens.  If you had worked
with usecases, you would call this preconditions.

Examples:

- Create records (model instances) / set up the database state.
- It's ok to call directly into your application model here.
- Log in a user (An exception to the no-interaction recommendation. Things
  that "happened earlier" are ok).

You might also use Given with a multiline table argument to set up database
records instead of fixtures hard-coded in steps. This way you can read
the scenario and make sense out of it without having to look elsewhere (at
the fixtures).

When
""""

Each of these steps should **describe the key action** the user (or
external system) performs. This is the interaction with your system which
should (or perhaps should not) cause some state to change.

Examples:

- Interact with a web page (`Requests`_/`Twill`_/`Selenium`_ *interaction*
  etc   should mostly go into When steps).
- Interact with some other user interface element.
- Developing a library? Kicking off some kind of action that has an
  observable effect somewhere else.

.. _`requests`: https://docs.python-requests.org/en/master/
.. _`twill`:    https://pypi.org/project/twill
.. _`selenium`: https://docs.seleniumhq.org/projects/webdriver/


Then
""""

Here we **observe outcomes**. The observations should be related to the
business value/benefit in your feature description. The observations should
also be on some kind of *output* - that is something that comes *out* of
the system (report, user interface, message) and not something that is
deeply buried inside it (that has no business value).

Examples:

- Verify that something related to the Given+When is (or is not) in the output
- Check that some external system has received the expected message (was an
  email with specific content sent?)

While it might be tempting to implement Then steps to just look in the
database - resist the temptation. You should only verify outcome that is
observable for the user (or external system) and databases usually are not.

And, But
""""""""

If you have several givens, whens or thens you could write:

.. code-block:: gherkin

    Scenario: Multiple Givens
      Given one thing
      Given another thing
      Given yet another thing
       When I open my eyes
       Then I see something
       Then I don't see something else

Or you can make it read more fluently by writing:

.. code-block:: gherkin

    Scenario: Multiple Givens
      Given one thing
        And another thing
        And yet another thing
       When I open my eyes
       Then I see something
        But I don't see something else

The two scenarios are identical to *behave* - steps beginning with "and" or
"but" are exactly the same kind of steps as all the others. They simply
mimic the step that precedes them.


Step Data
~~~~~~~~~

Steps may have some text or a table of data attached to them.

Substitution of scenario outline values will be done in step data text or
table data if the "<*name*>" texts appear within the step data text or
table cells.


Text
""""

Any text block following a step wrapped in ``"""`` lines will be associated
with the step.  This is the one case where indentation is actually parsed:
the leading whitespace is stripped from the text, and successive lines of
the text should have at least the same amount of whitespace as the first
line.

So for this rather contrived example:

.. code-block:: gherkin

   Scenario: some scenario
     Given a sample text loaded into the frobulator
        """
        Lorem ipsum dolor sit amet, consectetur adipisicing elit, sed do
        eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut
        enim ad minim veniam, quis nostrud exercitation ullamco laboris
        nisi ut aliquip ex ea commodo consequat. Duis aute irure dolor in
        reprehenderit in voluptate velit esse cillum dolore eu fugiat
        nulla pariatur. Excepteur sint occaecat cupidatat non proident,
        sunt in culpa qui officia deserunt mollit anim id est laborum.
        """
    When we activate the frobulator
    Then we will find it similar to English

The text is available to the Python step code as the ".text" attribute
in the :class:`~behave.runner.Context` variable passed into each step
function. The text supplied on the first step in a scenario will be
available on the context variable for the duration of that scenario. Any
further text present on a subsequent step will overwrite previously-set
text.


Table
"""""

You may associate a table of data with a step by simply entering it,
indented, following the step. This can be useful for loading specific
required data into a model.

The table formatting doesn't have to be strictly lined up but it does need
to have the same number of columns on each line. A column is anything
appearing between two vertical bars "|". Any whitespace between the column
content and the vertical bar is removed.

.. code-block:: gherkin

   Scenario: some scenario
     Given a set of specific users
        | name      | department  |
        | Barry     | Beer Cans   |
        | Pudey     | Silly Walks |
        | Two-Lumps | Silly Walks |

    When we count the number of people in each department
    Then we will find two people in "Silly Walks"
     But we will find one person in "Beer Cans"

The table is available to the Python step code as the ".table" attribute
in the :class:`~behave.runner.Context` variable passed into each step
function. The table is an instance of :class:`~behave.model.Table` and
for the example above could be accessed like so:

.. code-block:: python

  @given('a set of specific users')
  def step_impl(context):
      for row in context.table:
          model.add_user(name=row['name'], department=row['department'])

There's a variety of ways to access the table data - see the
:class:`~behave.model.Table` API documentation for the full details.


Tags
----

You may also "tag" parts of your feature file. At the simplest level this
allows *behave* to selectively check parts of your feature set.

You may tag features, scenarios or scenario outlines but nothing else.
Any tag that exists in a feature will be inherited by its scenarios and
scenario outlines.

Tags appear on the line preceding the feature or scenario you wish to tag.
You may have many space-separated tags on a single line.

A tag takes the form of the at symbol "@" followed by a word (which may
include underscores "_"). Valid tag lines include::

    @slow
    @wip
    @needs_database

For example:

.. code-block:: gherkin

    @wip @slow
    Feature: annual reporting
      Some description of a slow reporting system.

or:

.. code-block:: gherkin

    @wip
    @slow
    Feature: annual reporting
      Some description of a slow reporting system.

Tags may be used to `control your test run`_ by only including certain
features or scenarios based on tag selection. The tag information may also
be accessed from the `Python code backing up the tests`_.

.. _`control your test run`: #controlling-your-test-run-with-tags
.. _`Python code backing up the tests`: #accessing-tag-information-in-python


Controlling Your Test Run With Tags
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Given a feature file with:

.. code-block:: gherkin

    Feature: Fight or flight
      In order to increase the ninja survival rate,
      As a ninja commander
      I want my ninjas to decide whether to take on an
      opponent based on their skill levels

    @slow
    Scenario: Weaker opponent
      Given the ninja has a third level black-belt
      When attacked by a samurai
      Then the ninja should engage the opponent

    Scenario: Stronger opponent
      Given the ninja has a third level black-belt
      When attacked by Chuck Norris
      Then the ninja should run for his life


Running ``behave --tags=slow`` will run just the scenarios tagged
``@slow``. If you wish to check everything *except* the slow ones then you
may run ``behave --tags="not slow"``.

Another common use-case is to tag a scenario you're working on with
``@wip`` and then ``behave --tags=wip`` to just test that one case.

Tag selection on the command-line may be combined:

**--tags="wip or slow"**
   This will select all the cases tagged *either* "wip" or "slow".

**--tags="wip and slow"**
   This will select all the cases tagged *both* "wip" and "slow".

If a feature or scenario is tagged and then skipped because of a
command-line control then the *before_* and *after_* environment functions
will not be called for that feature or scenario.


Accessing Tag Information In Python
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The tags attached to a feature and scenario are available in
the environment functions via the "feature" or "scenario" object passed to
them. On those objects there is an attribute called "tags" which is a list
of the tag names attached, in the order they're found in the features file.

There are also :ref:`environmental controls <docid.tutorial.environmental-controls>`
specific to tags, so in the above example *behave* will attempt to invoke
an ``environment.py`` function ``before_tag`` and ``after_tag`` before and after
the Scenario tagged ``@slow``, passing in the name "slow".
If multiple tags are present then the functions will be called multiple times
with each tag in the order they're defined in the feature file.

Re-visiting the example from above; if only some of the features required a
browser and web server then you could tag them ``@fixture.browser`` and
``@fixture.webserver``:

.. code-block:: python

    # -- FILE: features/environment.py
    from behave.fixture import fixture, use_fixture_by_tag

    @fixture
    def webserver(context):
        # -- STEP: Setup browser fixture
        context.server = simple_server.WSGIServer(("", 8000))
        context.server.set_app(web_app.main(environment='test'))
        context.thread = threading.Thread(target=context.server.serve_forever)
        context.thread.start()
        yield context.server
        # -- STEP: Teardown/cleanup fixture
        context.server.shutdown()
        context.thread.join()

    @fixture
    def browser_chrome(context):
        # -- STEP: Setup browser fixture
        context.browser = webdriver.Chrome()
        yield context.browser
        # -- STEP: Teardown/cleanup fixture
        context.browser.quit()


    fixture_registry = {
        "fixture.browser":   browser_chrome,
        "fixture.webserver": webserver,
    }

    # -- BEHAVE HOOKS:
    def before_feature(context, feature):
        model.init(environment='test')

    def before_tag(context, tag):
        if tag.startswith("fixture."):
            # USE-FIXTURE FOR TAGS: @fixture.browser, @fixture.webserver
            return use_fixture_by_tag(tag, context, fixture_registry):


.. code-block:: gherkin

    # -- FILE: features/use_browser.feature
    # HINT: Fixture are automatically setutp and teardown via fixture-tags.
    @fixture.webserver
    @fixture.browser
    Feature: Use Webserver and browser
        ...


Languages Other Than English
----------------------------

English is the default language used in parsing feature files. If you wish
to use a different language you should check to see whether it is
available::

   behave --lang-list

This command lists all the supported languages. If yours is present then
you have two options:

1. add a line to the top of the feature files like (for French):

    # -- FILE: features/some.feature
    # language: fr

2. use the command-line switch ``--lang``::

    behave --lang=fr

The feature file keywords will now use the French translations. To see what
the language equivalents recognised by *behave* are, use::

   behave --lang-help fr


Modifications to the Gherkin Standard
-------------------------------------

*behave* can parse standard Gherkin files and extends Gherkin to allow
lowercase step keywords because these can sometimes allow more readable
feature specifications.
